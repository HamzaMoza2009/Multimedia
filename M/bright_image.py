import cv2

image = cv2.imread("image.jpg")
bright_image = cv2.convertScaleAbs(image, alpha=1, beta=100)
cv2.imshow("Orignal Image", image)
cv2.imshow("Median blur", bright_image)
cv2.waitKey(0)
cv2.destroyAllWindows()