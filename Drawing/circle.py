import cv2
import numpy as np

# Create a blank white image
image = np.ones((500, 500, 3), dtype=np.uint8) * 255

# Define the center and radius of the circle
center_coordinates = (250, 250)  # Center of the circle
radius = 100                     # Radius of the circle

# Define the color (Blue in BGR format) and thickness of the circle edge
color = (255, 0, 0)  # Blue color in BGR
thickness = 5        # Thickness of the circle edge (-1 for filled)

# Draw the circle on the image
cv2.circle(image, center_coordinates, radius, color, thickness)

# Display the result
cv2.imshow("Circle", image)
cv2.waitKey(0)
cv2.destroyAllWindows()
