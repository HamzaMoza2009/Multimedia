import cv2
import numpy as np

image = cv2.imread("image.jpg")

# Convert from BGR to HSV
hsv_image = cv2.cvtColor(image, cv2.COLOR_BGR2HSV)

# Effect of Saturation
saturation_channel = hsv_image[:, :, 1]

# Ask the user for the saturation multiplier
multiplier = float(input("Enter the saturation multiplier (e.g., 1.5): "))

# Apply the saturation effect with the user input
saturation_channel = np.clip(saturation_channel * multiplier, 0, 255)
hsv_image[:, :, 1] = saturation_channel

# Convert back from HSV to BGR
modified_image = cv2.cvtColor(hsv_image, cv2.COLOR_HSV2BGR)

# Display the images
cv2.imshow('Original Image', image)
cv2.imshow('Modified Saturation Image', modified_image)

cv2.waitKey(0)
cv2.destroyAllWindows()
