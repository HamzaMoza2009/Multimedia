import cv2
import numpy as np

# Create a blank white image
img = np.ones((400, 400, 3), dtype=np.uint8) * 255

# Draw a clipping window (green rectangle)
cv2.rectangle(img, (100, 100), (300, 300), (0, 255, 0), 2)

# Draw lines to be clipped
cv2.line(img, (50, 50), (350, 350), (255, 0, 0), 2)    # Blue line
cv2.line(img, (150, 50), (150, 350), (0, 0, 255), 2)   # Red line

# Display the result
cv2.imshow("Clipping Simulation", img)
cv2.waitKey(0)
cv2.destroyAllWindows()
