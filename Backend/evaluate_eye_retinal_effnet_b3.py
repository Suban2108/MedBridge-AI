import argparse
import csv
import gc
import json
import os
from pathlib import Path

os.environ.setdefault("TF_DETERMINISTIC_OPS", "1")

import numpy as np
import tensorflow as tf
from PIL import Image, ImageDraw, ImageFont
from sklearn.metrics import accuracy_score, classification_report, confusion_matrix
from sklearn.model_selection import train_test_split
from sklearn.utils.class_weight import compute_class_weight


IMAGE_SIZE = (224, 224)
BATCH_SIZE = 16
INITIAL_EPOCHS = 3
FINE_TUNE_EPOCHS = 2
SAMPLES_PER_CLASS = 100
SEEDS = (42, 123, 2024, 7, 21)
SPLIT_SEED = 42
FINE_TUNE_FRACTION = 0.30


def collect_images(data_dir):
    class_names = sorted(
        entry.name for entry in data_dir.iterdir() if entry.is_dir()
    )
    if len(class_names) < 2:
        raise ValueError(f"Expected at least two class directories in {data_dir}")

    class_to_index = {name: index for index, name in enumerate(class_names)}
    image_paths = []
    labels = []
    supported_extensions = {".jpg", ".jpeg", ".png", ".bmp", ".gif"}

    for class_name in class_names:
        for path in sorted((data_dir / class_name).rglob("*")):
            if path.is_file() and path.suffix.lower() in supported_extensions:
                image_paths.append(str(path.resolve()))
                labels.append(class_to_index[class_name])

    if not image_paths:
        raise ValueError(f"No supported images found in {data_dir}")

    return class_names, np.asarray(image_paths), np.asarray(labels, dtype=np.int32)


def balanced_subset(image_paths, labels, samples_per_class, seed):
    rng = np.random.default_rng(seed)
    selected = []
    for label in np.unique(labels):
        indices = np.flatnonzero(labels == label)
        if len(indices) < samples_per_class:
            raise ValueError(
                f"Class index {label} has {len(indices)} images; "
                f"need {samples_per_class}"
            )
        selected.extend(
            rng.choice(indices, size=samples_per_class, replace=False).tolist()
        )
    selected = np.asarray(sorted(selected), dtype=np.int64)
    return image_paths[selected], labels[selected]


def make_dataset(paths, labels, class_count, training, seed):
    dataset = tf.data.Dataset.from_tensor_slices((paths, labels))
    if training:
        dataset = dataset.shuffle(
            buffer_size=len(paths),
            seed=seed,
            reshuffle_each_iteration=True,
        )

    def load_image(path, label):
        image_bytes = tf.io.read_file(path)
        image = tf.io.decode_image(
            image_bytes,
            channels=3,
            expand_animations=False,
        )
        image.set_shape((None, None, 3))
        image = tf.image.resize(image, IMAGE_SIZE)
        image = tf.cast(image, tf.float32)
        label = tf.one_hot(label, depth=class_count)
        return image, label

    dataset = dataset.map(load_image, num_parallel_calls=tf.data.AUTOTUNE)
    dataset = dataset.batch(BATCH_SIZE)
    return dataset.prefetch(tf.data.AUTOTUNE)


def build_model(class_count):
    augmentation = tf.keras.Sequential(
        [
            tf.keras.layers.RandomRotation(0.1),
            tf.keras.layers.RandomZoom(0.1),
            tf.keras.layers.RandomFlip("horizontal"),
            tf.keras.layers.RandomBrightness(0.15, value_range=(0, 255)),
        ],
        name="data_augmentation",
    )
    backbone = tf.keras.applications.EfficientNetB3(
        include_top=False,
        weights="imagenet",
        input_shape=(*IMAGE_SIZE, 3),
    )
    backbone.trainable = False

    inputs = tf.keras.Input(shape=(*IMAGE_SIZE, 3))
    x = augmentation(inputs)
    x = backbone(x, training=False)
    x = tf.keras.layers.GlobalAveragePooling2D()(x)
    x = tf.keras.layers.Dense(512, activation="relu")(x)
    x = tf.keras.layers.BatchNormalization()(x)
    x = tf.keras.layers.Dropout(0.5)(x)
    outputs = tf.keras.layers.Dense(class_count, activation="softmax")(x)
    model = tf.keras.Model(inputs, outputs)
    return model, backbone


def make_callbacks():
    return [
        tf.keras.callbacks.EarlyStopping(
            monitor="val_loss",
            patience=6,
            restore_best_weights=True,
        ),
        tf.keras.callbacks.ReduceLROnPlateau(
            monitor="val_loss",
            factor=0.2,
            patience=3,
            min_lr=1e-7,
        ),
    ]


def append_csv(path, row):
    path.parent.mkdir(parents=True, exist_ok=True)
    write_header = not path.exists()
    with path.open("a", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=list(row))
        if write_header:
            writer.writeheader()
        writer.writerow(row)


def save_error_contact_sheet(predictions, path, max_examples=24):
    errors = [row for row in predictions if row["true_label"] != row["predicted_label"]]
    errors.sort(key=lambda row: row["confidence"], reverse=True)
    errors = errors[:max_examples]
    if not errors:
        return

    columns = 4
    cell_width = 300
    image_height = 260
    label_height = 70
    rows = (len(errors) + columns - 1) // columns
    sheet = Image.new(
        "RGB",
        (columns * cell_width, rows * (image_height + label_height)),
        "white",
    )
    draw = ImageDraw.Draw(sheet)
    font = ImageFont.load_default()

    for index, error in enumerate(errors):
        x = (index % columns) * cell_width
        y = (index // columns) * (image_height + label_height)
        with Image.open(error["image_path"]) as source:
            image = source.convert("RGB")
            image.thumbnail((cell_width - 12, image_height - 12))
            offset_x = x + (cell_width - image.width) // 2
            offset_y = y + (image_height - image.height) // 2
            sheet.paste(image, (offset_x, offset_y))
        draw.text(
            (x + 6, y + image_height + 4),
            f"Seed {error['seed']} | True: {error['true_label']}",
            fill="black",
            font=font,
        )
        draw.text(
            (x + 6, y + image_height + 24),
            f"Predicted: {error['predicted_label']} ({error['confidence']:.1%})",
            fill="black",
            font=font,
        )

    path.parent.mkdir(parents=True, exist_ok=True)
    sheet.save(path)


def main():
    parser = argparse.ArgumentParser(
        description="Evaluate retinal EfficientNetB3 over multiple random seeds."
    )
    parser.add_argument(
        "--data-dir",
        type=Path,
        default=Path(__file__).parent / "data" / "eye_retinal",
    )
    parser.add_argument(
        "--output-dir",
        type=Path,
        default=Path(__file__).parent / "evaluation" / "effnet_b3_retinal_pilot",
    )
    args = parser.parse_args()
    args.output_dir.mkdir(parents=True, exist_ok=True)

    class_names, all_image_paths, all_labels = collect_images(args.data_dir)
    image_paths, labels = balanced_subset(
        all_image_paths,
        all_labels,
        samples_per_class=SAMPLES_PER_CLASS,
        seed=SPLIT_SEED,
    )
    train_val_indices, test_indices = train_test_split(
        np.arange(len(labels)),
        test_size=0.15,
        random_state=SPLIT_SEED,
        stratify=labels,
    )
    train_indices, val_indices = train_test_split(
        train_val_indices,
        test_size=0.15 / 0.85,
        random_state=SPLIT_SEED,
        stratify=labels[train_val_indices],
    )

    class_weights = compute_class_weight(
        class_weight="balanced",
        classes=np.arange(len(class_names)),
        y=labels[train_indices],
    )
    class_weight_map = {
        index: float(weight) for index, weight in enumerate(class_weights)
    }

    split_manifest = {
        "split_seed": SPLIT_SEED,
        "train_count": int(len(train_indices)),
        "validation_count": int(len(val_indices)),
        "test_count": int(len(test_indices)),
        "class_names": class_names,
        "source_image_count": int(len(all_image_paths)),
        "sampled_per_class": SAMPLES_PER_CLASS,
        "class_counts": {
            name: int(np.sum(labels == index))
            for index, name in enumerate(class_names)
        },
        "class_weights": {
            class_names[index]: weight
            for index, weight in class_weight_map.items()
        },
    }
    (args.output_dir / "split_manifest.json").write_text(
        json.dumps(split_manifest, indent=2) + "\n",
        encoding="utf-8",
    )

    test_ds = make_dataset(
        image_paths[test_indices],
        labels[test_indices],
        len(class_names),
        training=False,
        seed=SPLIT_SEED,
    )
    all_predictions = []
    accuracies = []

    print(
        f"Dataset: {len(image_paths)} images, {len(class_names)} classes; "
        f"train/validation/test = {len(train_indices)}/{len(val_indices)}/"
        f"{len(test_indices)}",
        flush=True,
    )
    print(f"Classes: {', '.join(class_names)}", flush=True)
    print(f"TensorFlow devices: {tf.config.list_physical_devices()}", flush=True)

    for seed in SEEDS:
        print(f"\n===== Seed {seed} =====", flush=True)
        tf.keras.backend.clear_session()
        tf.keras.utils.set_random_seed(seed)

        train_ds = make_dataset(
            image_paths[train_indices],
            labels[train_indices],
            len(class_names),
            training=True,
            seed=seed,
        )
        val_ds = make_dataset(
            image_paths[val_indices],
            labels[val_indices],
            len(class_names),
            training=False,
            seed=SPLIT_SEED,
        )

        model, backbone = build_model(len(class_names))
        model.compile(
            optimizer=tf.keras.optimizers.Adam(learning_rate=1e-4),
            loss="categorical_crossentropy",
            metrics=["accuracy"],
        )
        initial_history = model.fit(
            train_ds,
            validation_data=val_ds,
            epochs=INITIAL_EPOCHS,
            class_weight=class_weight_map,
            callbacks=make_callbacks(),
            shuffle=False,
            verbose=2,
        )
        initial_best_epoch = int(np.argmin(initial_history.history["val_loss"]) + 1)

        backbone.trainable = True
        fine_tune_start = int(len(backbone.layers) * (1 - FINE_TUNE_FRACTION))
        for layer in backbone.layers[:fine_tune_start]:
            layer.trainable = False
        for layer in backbone.layers[fine_tune_start:]:
            if isinstance(layer, tf.keras.layers.BatchNormalization):
                layer.trainable = False

        model.compile(
            optimizer=tf.keras.optimizers.Adam(learning_rate=1e-5),
            loss="categorical_crossentropy",
            metrics=["accuracy"],
        )
        fine_tune_history = model.fit(
            train_ds,
            validation_data=val_ds,
            epochs=FINE_TUNE_EPOCHS,
            class_weight=class_weight_map,
            callbacks=make_callbacks(),
            shuffle=False,
            verbose=2,
        )
        fine_best_epoch = int(np.argmin(fine_tune_history.history["val_loss"]) + 1)

        probabilities = model.predict(test_ds, verbose=0)
        predicted_indices = probabilities.argmax(axis=1)
        true_indices = labels[test_indices]
        accuracy = float(accuracy_score(true_indices, predicted_indices))
        report = classification_report(
            true_indices,
            predicted_indices,
            labels=np.arange(len(class_names)),
            target_names=class_names,
            output_dict=True,
            zero_division=0,
        )
        confusion = confusion_matrix(
            true_indices,
            predicted_indices,
            labels=np.arange(len(class_names)),
        )

        run_predictions = []
        for index, (sample_index, predicted_index) in enumerate(
            zip(test_indices, predicted_indices)
        ):
            prediction_row = {
                "seed": seed,
                "image_path": str(image_paths[sample_index]),
                "true_label": class_names[labels[sample_index]],
                "predicted_label": class_names[predicted_index],
                "confidence": float(probabilities[index, predicted_index]),
            }
            run_predictions.append(prediction_row)
            if prediction_row["true_label"] != prediction_row["predicted_label"]:
                all_predictions.append(prediction_row)

        append_csv(
            args.output_dir / "results_by_seed.csv",
            {
                "seed": seed,
                "test_accuracy_percent": round(accuracy * 100, 4),
                "test_correct": int(np.sum(true_indices == predicted_indices)),
                "test_total": int(len(true_indices)),
                "initial_best_epoch": initial_best_epoch,
                "fine_tune_best_epoch": fine_best_epoch,
            },
        )
        with (args.output_dir / "test_predictions_by_seed.csv").open(
            "a", newline="", encoding="utf-8"
        ) as file:
            writer = csv.DictWriter(file, fieldnames=list(run_predictions[0]))
            if file.tell() == 0:
                writer.writeheader()
            writer.writerows(run_predictions)

        (args.output_dir / f"confusion_matrix_seed_{seed}.json").write_text(
            json.dumps(
                {
                    "class_names": class_names,
                    "matrix": confusion.tolist(),
                },
                indent=2,
            )
            + "\n",
            encoding="utf-8",
        )
        (args.output_dir / f"classification_report_seed_{seed}.json").write_text(
            json.dumps(report, indent=2) + "\n",
            encoding="utf-8",
        )
        accuracies.append(accuracy)
        print(
            f"Seed {seed}: test accuracy {accuracy * 100:.2f}% "
            f"({int(np.sum(true_indices == predicted_indices))}/{len(true_indices)})",
            flush=True,
        )

        del model, backbone, train_ds, val_ds, probabilities
        gc.collect()

    mean_accuracy = float(np.mean(accuracies))
    sample_sd = float(np.std(accuracies, ddof=1))
    summary = {
        "image_size": list(IMAGE_SIZE),
        "batch_size": BATCH_SIZE,
        "initial_epochs_max": INITIAL_EPOCHS,
        "fine_tune_epochs_max": FINE_TUNE_EPOCHS,
        "samples_per_class": SAMPLES_PER_CLASS,
        "seeds": list(SEEDS),
        "test_accuracy_percent_by_seed": {
            str(seed): round(accuracy * 100, 4)
            for seed, accuracy in zip(SEEDS, accuracies)
        },
        "mean_test_accuracy_percent": round(mean_accuracy * 100, 4),
        "sample_sd_test_accuracy_percent": round(sample_sd * 100, 4),
        "misclassification_count_across_runs": len(all_predictions),
        "evaluation": "fixed stratified 15% test split; split seed 42",
    }
    (args.output_dir / "summary.json").write_text(
        json.dumps(summary, indent=2) + "\n",
        encoding="utf-8",
    )
    with (args.output_dir / "misclassifications.csv").open(
        "w", newline="", encoding="utf-8"
    ) as file:
        fieldnames = [
            "seed",
            "image_path",
            "true_label",
            "predicted_label",
            "confidence",
        ]
        writer = csv.DictWriter(file, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(all_predictions)

    save_error_contact_sheet(
        all_predictions,
        args.output_dir / "misclassification_examples.png",
    )
    print(
        f"\nMean test accuracy: {mean_accuracy * 100:.2f}% "
        f"± {sample_sd * 100:.2f}% (sample SD)",
        flush=True,
    )
    print(f"Results saved to: {args.output_dir.resolve()}", flush=True)


if __name__ == "__main__":
    main()
