# EfficientNetB3 Five-Seed Evaluation

## Configuration requested in the screenshot

The following configuration was transcribed from the experiment settings shared
in the instructor's screenshot:

| Setting | Value |
|---|---|
| Architecture | EfficientNetB3 |
| Pretrained weights | ImageNet |
| Framework | TensorFlow / Keras |
| Input image size | 380 × 380 |
| Batch size | 16 |
| Initial training epochs | 40 |
| Fine-tuning epochs | 15 |
| Optimizer | Adam |
| Initial learning rate | 0.0001 |
| Fine-tuning learning rate | 0.00001 |
| Loss | Categorical cross-entropy |
| Output activation | Softmax |
| Classification head | Global average pooling, dense layer (512 units), dropout (0.5) |
| Batch normalization | Enabled |
| Data augmentation | Rotation, zoom, horizontal flip, brightness adjustment |
| Early stopping | Patience of 6 |
| Learning-rate scheduler | ReduceLROnPlateau |
| Class imbalance | Class weights |

## Accelerated pilot actually being run

The full screenshot configuration was too slow on this machine, which exposes
CPU only. Its first 380 × 380 training run was stopped before the first epoch
completed, so it produced no accuracy result. With the user's approval, the
five-seed run was performed as an explicitly non-equivalent pilot:

| Setting | Pilot value |
|---|---|
| Architecture and pretrained weights | EfficientNetB3, ImageNet |
| Input image size | 224 × 224 |
| Batch size | 16 |
| Training subset | 100 randomly selected images per class (400 total) |
| Data split | Fixed stratified 70% train / 15% validation / 15% test |
| Initial training | Up to 3 epochs, pretrained backbone frozen |
| Fine-tuning | Up to 2 epochs, final 30% of backbone layers unfrozen; batch-normalization layers frozen |
| Seeds | 42, 123, 2024, 7, 21 |
| Device | CPU |

The same balanced sample and split are used for every seed; the seed changes
model initialization, training shuffle, and augmentation. These pilot results
must not be presented as results from the full-size, 380 × 380, 40 + 15 epoch
experiment.

## Accuracy by random seed

Accuracy below is measured on the held-out test partition. The test partition
is not used for early stopping or model selection.

The accelerated five-seed pilot is complete. These measurements are from the
same fixed 60-image test split; the percentages are test accuracy, not the
confidence scores shown by the model.

| Seed | Accuracy | Correct / total | Notes |
|---:|---:|---:|---|
| 42 | 58.33% | 35 / 60 | Complete |
| 123 | 63.33% | 38 / 60 | Complete |
| 2024 | 53.33% | 32 / 60 | Complete |
| 7 | 65.00% | 39 / 60 | Complete |
| 21 | 70.00% | 42 / 60 | Complete |
| **Mean ± sample SD** | **62.00% ± 6.39%** | — | Across the five seed runs |

The standard deviation is the sample SD (`ddof=1`), calculated from the five
unrounded test accuracies.

## Experiment notes

- Dataset: `Backend/data/eye_retinal` (cataract, diabetic retinopathy, glaucoma, normal).
- Source dataset: 4,233 valid images; pilot uses 100 per class.
- Pilot split: 279 training / 61 validation / 60 test images (stratified).
- The balanced pilot subset yields equal class weights; no weighting adjustment is needed for this subset.
- Record the best validation-loss epoch for each phase and the final held-out accuracy.
- Do not substitute training accuracy for held-out accuracy.
- The test set contains only 60 images, so one prediction changes a run's accuracy by 1.67 percentage points.
- The repository's existing eye-training scripts use EfficientNet-B0 and
  224 × 224 inputs; they are not results for this EfficientNetB3 configuration.

## Misclassification examples

The [contact sheet](./Backend/evaluation/effnet_b3_retinal_pilot/misclassification_examples.png)
shows up to 24 high-confidence incorrect predictions, with seed, true label,
predicted label, and confidence. The
[full misclassification list](./Backend/evaluation/effnet_b3_retinal_pilot/misclassifications.csv)
contains each incorrect prediction for all five runs.

Across the five repeated test evaluations, diabetic-retinopathy images were
most often predicted as normal (56 of 75 predictions), followed by glaucoma
predicted as normal (35 of 75). The contact sheet includes examples with
subtle retinal findings and variation in image illumination, contrast, and
focus. These are possible factors, not verified causes; the short training
schedule and small per-class training sample are also important limitations.
The combined counts repeat the same test images across seeds and must not be
treated as 300 independent test images.

Detailed per-seed metrics, confusion matrices, and the split manifest are in
`Backend/evaluation/effnet_b3_retinal_pilot/`. Reproduce the pilot from the
`Backend` directory with:

```bash
python3 evaluate_eye_retinal_effnet_b3.py
```
