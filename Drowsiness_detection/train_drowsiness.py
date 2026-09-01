import pathlib
import tensorflow as tf
import matplotlib.pyplot as plt

# ============================================================
# 1. CONFIGURATION
# ============================================================

DATASET_DIR = pathlib.Path("mrleyedataset")

IMG_SIZE = (96, 96)
BATCH_SIZE = 16
EPOCHS = 5

CLASSES = ["Close-Eyes", "Open-Eyes"]

MODEL_DIR = pathlib.Path("models")
RESULTS_DIR = pathlib.Path("results")

MODEL_DIR.mkdir(exist_ok=True)
RESULTS_DIR.mkdir(exist_ok=True)

print("=" * 60)
print("DROWSINESS EYE-STATE CLASSIFIER")
print("=" * 60)

# ============================================================
# 2. CHECK DATASET
# ============================================================

close_dir = DATASET_DIR / "Close-Eyes"
open_dir = DATASET_DIR / "Open-Eyes"

if not close_dir.exists():
    raise FileNotFoundError(
        f"Close-Eyes folder not found: {close_dir}"
    )

if not open_dir.exists():
    raise FileNotFoundError(
        f"Open-Eyes folder not found: {open_dir}"
    )

# Count image files
image_extensions = {
    ".jpg", ".jpeg", ".png", ".bmp", ".webp"
}

close_count = sum(
    1 for f in close_dir.iterdir()
    if f.is_file() and f.suffix.lower() in image_extensions
)

open_count = sum(
    1 for f in open_dir.iterdir()
    if f.is_file() and f.suffix.lower() in image_extensions
)

total_count = close_count + open_count

print("\nDataset:")
print(f"Closed-eye images : {close_count}")
print(f"Open-eye images   : {open_count}")
print(f"Total images      : {total_count}")

# ============================================================
# 3. LOAD TRAINING DATA
# ============================================================

print("\nLoading training dataset...")

train_ds = tf.keras.utils.image_dataset_from_directory(
    DATASET_DIR,
    class_names=CLASSES,
    validation_split=0.20,
    subset="training",
    seed=42,
    image_size=IMG_SIZE,
    batch_size=BATCH_SIZE,
    label_mode="binary",
    shuffle=True
)

print("\nLoading validation dataset...")

val_ds = tf.keras.utils.image_dataset_from_directory(
    DATASET_DIR,
    class_names=CLASSES,
    validation_split=0.20,
    subset="validation",
    seed=42,
    image_size=IMG_SIZE,
    batch_size=BATCH_SIZE,
    label_mode="binary",
    shuffle=False
)

print("\nClass mapping:")
print("0 =", CLASSES[0], "(Closed Eyes)")
print("1 =", CLASSES[1], "(Open Eyes)")

# ============================================================
# 4. OPTIMIZE DATA PIPELINE
# ============================================================

AUTOTUNE = tf.data.AUTOTUNE

# Do NOT use cache() because your dataset is very large.
train_ds = train_ds.prefetch(AUTOTUNE)
val_ds = val_ds.prefetch(AUTOTUNE)

# ============================================================
# 5. DATA AUGMENTATION
# ============================================================

augmentation = tf.keras.Sequential(
    [
        tf.keras.layers.RandomFlip(
            "horizontal"
        ),

        tf.keras.layers.RandomRotation(
            0.05
        ),

        tf.keras.layers.RandomBrightness(
            0.15
        ),
    ],
    name="data_augmentation"
)

# ============================================================
# 6. LOAD MOBILENETV2
# ============================================================

print("\nLoading MobileNetV2...")

base_model = tf.keras.applications.MobileNetV2(
    input_shape=IMG_SIZE + (3,),
    include_top=False,
    weights="imagenet"
)

# Freeze pretrained MobileNetV2
base_model.trainable = False

print("MobileNetV2 loaded successfully.")
print("Pretrained layers are frozen.")

# ============================================================
# 7. BUILD MODEL
# ============================================================

inputs = tf.keras.Input(
    shape=IMG_SIZE + (3,),
    name="eye_image"
)

# Data augmentation
x = augmentation(inputs)

# MobileNetV2 preprocessing
x = tf.keras.applications.mobilenet_v2.preprocess_input(x)

# Feature extraction
x = base_model(
    x,
    training=False
)

# Convert feature maps to feature vector
x = tf.keras.layers.GlobalAveragePooling2D()(x)

# Dropout to reduce overfitting
x = tf.keras.layers.Dropout(
    0.3
)(x)

# Binary classification
outputs = tf.keras.layers.Dense(
    1,
    activation="sigmoid",
    name="eye_state"
)(x)

model = tf.keras.Model(
    inputs=inputs,
    outputs=outputs,
    name="DrowsinessEyeClassifier"
)

# ============================================================
# 8. COMPILE MODEL
# ============================================================

model.compile(
    optimizer=tf.keras.optimizers.Adam(
        learning_rate=0.001
    ),

    loss="binary_crossentropy",

    metrics=[
        "accuracy"
    ]
)

print("\nModel created successfully.")

# ============================================================
# 9. MODEL SUMMARY
# ============================================================

model.summary()

# ============================================================
# 10. CALLBACKS
# ============================================================

# Save the BEST model
checkpoint = tf.keras.callbacks.ModelCheckpoint(
    filepath=str(
        MODEL_DIR / "drowsiness_best.keras"
    ),

    monitor="val_accuracy",

    mode="max",

    save_best_only=True,

    verbose=1
)

# Stop training if validation loss stops improving
early_stop = tf.keras.callbacks.EarlyStopping(
    monitor="val_loss",

    patience=2,

    restore_best_weights=True,

    verbose=1
)

# Reduce learning rate if validation loss stops improving
reduce_lr = tf.keras.callbacks.ReduceLROnPlateau(
    monitor="val_loss",

    factor=0.5,

    patience=1,

    min_lr=0.000001,

    verbose=1
)

# ============================================================
# 11. TRAIN MODEL
# ============================================================

print("\n" + "=" * 60)
print("STARTING TRAINING")
print("=" * 60)

print(f"Image size : {IMG_SIZE}")
print(f"Batch size : {BATCH_SIZE}")
print(f"Epochs     : {EPOCHS}")

history = model.fit(
    train_ds,

    validation_data=val_ds,

    epochs=EPOCHS,

    callbacks=[
        checkpoint,
        early_stop,
        reduce_lr
    ]
)

# ============================================================
# 12. EVALUATE MODEL
# ============================================================

print("\n" + "=" * 60)
print("MODEL EVALUATION")
print("=" * 60)

loss, accuracy = model.evaluate(
    val_ds,
    verbose=1
)

print("\nValidation Results:")
print(
    f"Validation Loss     : {loss:.4f}"
)

print(
    f"Validation Accuracy : {accuracy * 100:.2f}%"
)

# ============================================================
# 13. SAVE FINAL MODEL
# ============================================================

final_model_path = (
    MODEL_DIR / "drowsiness_eye.keras"
)

model.save(
    final_model_path
)

print("\nFinal model saved:")
print(final_model_path)

# ============================================================
# 14. TRAINING ACCURACY GRAPH
# ============================================================

plt.figure(figsize=(10, 5))

plt.plot(
    history.history["accuracy"],
    label="Training Accuracy"
)

plt.plot(
    history.history["val_accuracy"],
    label="Validation Accuracy"
)

plt.xlabel("Epoch")
plt.ylabel("Accuracy")

plt.title(
    "Training vs Validation Accuracy"
)

plt.legend()

accuracy_path = (
    RESULTS_DIR / "accuracy.png"
)

plt.savefig(
    accuracy_path,
    dpi=150,
    bbox_inches="tight"
)

plt.close()

# ============================================================
# 15. TRAINING LOSS GRAPH
# ============================================================

plt.figure(figsize=(10, 5))

plt.plot(
    history.history["loss"],
    label="Training Loss"
)

plt.plot(
    history.history["val_loss"],
    label="Validation Loss"
)

plt.xlabel("Epoch")
plt.ylabel("Loss")

plt.title(
    "Training vs Validation Loss"
)

plt.legend()

loss_path = (
    RESULTS_DIR / "loss.png"
)

plt.savefig(
    loss_path,
    dpi=150,
    bbox_inches="tight"
)

plt.close()

# ============================================================
# 16. FINAL OUTPUT
# ============================================================

print("\n" + "=" * 60)
print("TRAINING COMPLETED SUCCESSFULLY")
print("=" * 60)

print("\nBest model:")
print(
    MODEL_DIR / "drowsiness_best.keras"
)

print("\nFinal model:")
print(
    MODEL_DIR / "drowsiness_eye.keras"
)

print("\nTraining graphs:")
print(
    RESULTS_DIR / "accuracy.png"
)

print(
    RESULTS_DIR / "loss.png"
)

print(
    f"\nFinal validation accuracy: "
    f"{accuracy * 100:.2f}%"
)