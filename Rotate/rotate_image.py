import cv2
import imutils
image = cv2.imread("image.jpg")
rotated = imutils.rotate(image,180)
cv2.imshow("Orignal Image", image)
cv2.imshow("Median blur", rotated)
cv2.waitKey(0)
cv2.destroyAllWindows()