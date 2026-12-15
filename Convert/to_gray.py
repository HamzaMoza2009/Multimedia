import cv2

# Load the 24-bit color image (RGB)
image = cv2.imread("image.jpg")

# Convert the 24-bit color image to an 8-bit grayscale image
grayscale_image = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)

# Display the original 24-bit image and the converted 8-bit grayscale image
cv2.imshow('Original 24-bit RGB Image', image)
cv2.imshow('Converted 8-bit Grayscale Image', grayscale_image)

cv2.waitKey(0)
cv2.destroyAllWindows()
