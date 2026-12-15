import cv2
import numpy as np

# Create a blank image
img = np.ones((300, 300, 3), dtype=np.uint8) * 255

# Draw a green rectangle on the image
cv2.rectangle(img, (100, 100), (200, 200), (0, 255, 0), -1)

# Define the center of rotation, angle, and scale
center = (img.shape[1] // 2, img.shape[0] // 2)  # Center of the image
angle = 45  # Rotation angle in degrees
scale = 1.0  # Scale factor

# Get the rotation matrix and apply the transformation
rotation_matrix = cv2.getRotationMatrix2D(center, angle, scale)
rotated_img = cv2.warpAffine(img, rotation_matrix, (img.shape[1], img.shape[0]))

# Display the original and rotated images
cv2.imshow("Original Image", img)
cv2.imshow("Rotated Image", rotated_img)
cv2.waitKey(0)
cv2.destroyAllWindows()
