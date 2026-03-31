import tensorflow as tf
from tensorflow.keras.preprocessing.image import ImageDataGenerator
from tensorflow.keras.applications import MobileNetV2
from tensorflow.keras.layers import Dense, GlobalAveragePooling2D, Dropout, BatchNormalization, Conv2D
from tensorflow.keras.regularizers import l2
from tensorflow.keras.models import Model
from tensorflow.keras.callbacks import EarlyStopping, ReduceLROnPlateau, ModelCheckpoint
import numpy as np
import json
import os

# 1. SETTINGS
IMG_SIZE = 224
BATCH_SIZE = 32
INITIAL_EPOCHS = 15 # Increased slightly for more spatial layer convergence
FINE_TUNE_EPOCHS = 15
TRAIN_DIR = 'Dataset/train'
VAL_DIR = 'Dataset/val'

# 2. DATA PREPARATION (Advanced Augmentation)
print("Loading data with advanced augmentation...")

def custom_preprocessing(image):
    """
    Applies custom brightness, contrast, and color alterations to improve the model's 
    robustness to real-world edge cases like low lighting, blur, and varied skin tones.
    """
    image = tf.image.random_contrast(image, lower=0.8, upper=1.2)
    image = tf.image.random_brightness(image, max_delta=0.1)
    image = tf.image.random_saturation(image, lower=0.9, upper=1.1)
    
    # Standard mobilenet v2 normalization [-1, 1]
    return tf.keras.applications.mobilenet_v2.preprocess_input(image)

train_datagen = ImageDataGenerator(
    preprocessing_function=custom_preprocessing,
    rotation_range=40,
    width_shift_range=0.2,
    height_shift_range=0.2,
    shear_range=0.2,
    zoom_range=0.3,
    horizontal_flip=True,
    vertical_flip=True,
    fill_mode='nearest'
)

val_datagen = ImageDataGenerator(preprocessing_function=tf.keras.applications.mobilenet_v2.preprocess_input)

train_generator = train_datagen.flow_from_directory(
    TRAIN_DIR,
    target_size=(IMG_SIZE, IMG_SIZE),
    batch_size=BATCH_SIZE,
    class_mode='categorical',
    shuffle=True
)

val_generator = val_datagen.flow_from_directory(
    VAL_DIR,
    target_size=(IMG_SIZE, IMG_SIZE),
    batch_size=BATCH_SIZE,
    class_mode='categorical',
    shuffle=False
)

# SAVE CLASS NAMES
class_indices = train_generator.class_indices
with open("class_names.json", "w") as f:
    json.dump(class_indices, f)
print(f"Saved {len(class_indices)} class names to class_names.json")

# CLASS WEIGHT BALANCING
# Calculate class weights manually to handle skewed datasets (e.g. lots of normal, few melanomas)
class_counts = np.bincount(train_generator.classes)
total_samples = np.sum(class_counts)
num_classes = len(class_counts)
class_weights = {i: total_samples / (num_classes * count) for i, count in enumerate(class_counts)}
print("Calculated class weights for balanced learning.")

# 3. BUILD MODEL (Transfer Learning with Customized Convolution Layout)
print("Building model for Stage 1: Training top layers...")
base_model = MobileNetV2(weights='imagenet', include_top=False, input_shape=(IMG_SIZE, IMG_SIZE, 3))
base_model.trainable = False  # Freeze base layers for initial training

x = base_model.output

# --- ADVANCED CNN ARCHITECTURE EXTRACTION ---
# Extra convolution layers capture complex lesion textures before average pooling
x = Conv2D(512, (3, 3), padding='same', activation='relu', kernel_regularizer=l2(0.001))(x)
x = BatchNormalization()(x)
x = Dropout(0.2)(x)
x = Conv2D(512, (3, 3), padding='same', activation='relu', kernel_regularizer=l2(0.001))(x)
x = BatchNormalization()(x)
# --------------------------------------------

x = GlobalAveragePooling2D()(x)
x = Dense(256, activation='relu', kernel_regularizer=l2(0.001))(x)
x = Dropout(0.4)(x)
x = Dense(128, activation='relu', kernel_regularizer=l2(0.001))(x)
x = Dropout(0.3)(x)
predictions = Dense(len(class_indices), activation='softmax')(x)

model = Model(inputs=base_model.input, outputs=predictions)

# 4. STAGE 1 TRAINING (Initial Head)
model.compile(optimizer=tf.keras.optimizers.Adam(learning_rate=0.0005), 
              loss='categorical_crossentropy', 
              metrics=['accuracy'])

callbacks = [
    EarlyStopping(monitor='val_loss', patience=6, restore_best_weights=True, verbose=1),
    ReduceLROnPlateau(monitor='val_loss', factor=0.5, patience=3, min_lr=0.00001, verbose=1),
    ModelCheckpoint('best_skin_model.h5', monitor='val_accuracy', save_best_only=True, mode='max', verbose=1)
]

print(f"Starting Stage 1 training for {INITIAL_EPOCHS} epochs...")
history_stage1 = model.fit(
    train_generator,
    epochs=INITIAL_EPOCHS,
    validation_data=val_generator,
    class_weight=class_weights,
    callbacks=callbacks
)

# 5. STAGE 2: FINE-TUNING (Unfreeze top layers)
print("\nUnfreezing base model for fine-tuning...")
base_model.trainable = True

# We only want to fine-tune the high-level features, not the generic low-level filters.
# Let's freeze the first 100 layers and unfreeze the rest.
for layer in base_model.layers[:100]:
    layer.trainable = False

# Recompile with a very low learning rate
model.compile(optimizer=tf.keras.optimizers.Adam(learning_rate=1e-5), 
              loss='categorical_crossentropy', 
              metrics=['accuracy'])

print(f"Starting Stage 2 fine-tuning for {FINE_TUNE_EPOCHS} epochs...")
initial_epoch = len(history_stage1.history['loss'])
model.fit(
    train_generator,
    epochs=initial_epoch + FINE_TUNE_EPOCHS,
    initial_epoch=initial_epoch,
    validation_data=val_generator,
    class_weight=class_weights,
    callbacks=callbacks
)

# 6. SAVE FINAL MODEL
model.save("skin_disease_model.h5")
print("\nSuccessfully trained and saved: skin_disease_model.h5")