import cv2
import numpy as np

# Create a blank image
img = np.ones((300, 300, 3), dtype=np.uint8) * 255

# Draw a green rectangle on the image
cv2.rectangle(img, (100, 100), (200, 200), (0, 255, 0), -1)

# Scale the image by a factor of 1.5 in both x and y directions
scaled_img = cv2.resize(img, None, fx=1.5, fy=1.5, interpolation=cv2.INTER_LINEAR)

# Display the original and scaled images
cv2.imshow("Original Image", img)
cv2.imshow("Scaled Image", scaled_img)
cv2.waitKey(0)
cv2.destroyAllWindows()
