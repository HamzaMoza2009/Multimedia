import cv2
import imutils
image = cv2.imread("image.jpg")
x = 30
y = 20 
translated = imutils.translate(image, x, y)
cv2.imshow("Original Image", image)
cv2.imshow("Moved Image", translated)
cv2.waitKey(0)
cv2.destroyAllWindows()