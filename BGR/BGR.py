import cv2
gray_image = cv2.imread('image.jpg', cv2.IMREAD_GRAYSCALE)
bgr_image = cv2.cvtColor(gray_image, cv2.COLOR_GRAY2BGR)
bgr_image[:,:,0] = 0
bgr_image[:,:,1] = 0

cv2.imshow("Grayscale Image", gray_image)
cv2.imshow("Red Channel Image", bgr_image)
cv2.waitKey(0)
cv2.destroyAllWindows()