import cv2
import numpy as np

# Create a blank white image
image = np.ones((500, 500, 3), dtype=np.uint8) * 255

# Define the starting and ending coordinates of the line
start_point = (50, 100)   # Starting coordinates
end_point = (450, 400)    # Ending coordinates

# Define the color (Red in BGR format) and thickness of the line
color = (0, 0, 255)  # Red color in BGR
thickness = 5        # Thickness of the line

# Draw the line on the image
cv2.line(image, start_point, end_point, color, thickness)

# Display the result
cv2.imshow("Straight Line", image)
cv2.waitKey(0)
cv2.destroyAllWindows()
