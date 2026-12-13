import cv2
import imutils
image = cv2.imread("image.jpg")
x = 100
y = 200 
translated = imutils.resize(image, x, y)
cv2.imshow("Original Image", image)
cv2.imshow("Rizes Image", translated)
cv2.waitKey(0)
cv2.destroyAllWindows()