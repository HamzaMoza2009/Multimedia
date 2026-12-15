import cv2
import numpy as np

image = cv2.imread("image.jpg")

# Convert the image to HSV color space
hsv_image = cv2.cvtColor(image, cv2.COLOR_BGR2HSV)

# Get user input for the value adjustment
value_adjustment = int(input("Enter the value adjustment amount: "))

# Effect of Value
value_Channel = hsv_image[:, :, 2]
value_Channel = np.clip(value_Channel + value_adjustment, a_min=0, a_max=255)
hsv_image[:, :, 2] = value_Channel

# Convert back from HSV to BGR
modified_image = cv2.cvtColor(hsv_image, cv2.COLOR_HSV2BGR)

# Display the images
cv2.imshow('Original Image', image)
cv2.imshow('Modified Hue Image', modified_image)

cv2.waitKey(0)
cv2.destroyAllWindows()
