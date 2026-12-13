import cv2

image = cv2.imread("image.jpg")
denoised_image = cv2.medianBlur(image, ksize=7)
cv2.imshow("Original Image", image)
cv2.imshow("Median blur", denoised_image)
cv2.waitKey(0)
cv2.destroyAllWindows()