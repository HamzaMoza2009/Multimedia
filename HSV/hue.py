import cv2

image = cv2.imread("image.jpg")

# Convert BGR to HSV
hsv_image = cv2.cvtColor(image, cv2.COLOR_BGR2HSV)

# Get hue shift value from the user
hue_shift = int(input("Enter the hue shift value (0-179): "))

# Modify the Hue channel
hue_channel = hsv_image[:, :, 0]
hue_channel = (hue_channel + hue_shift) % 180
hsv_image[:, :, 0] = hue_channel

# Convert back to BGR
modified_image = cv2.cvtColor(hsv_image, cv2.COLOR_HSV2BGR)

# Display the images
cv2.imshow('Original Image', image)
cv2.imshow('Modified Hue Image', modified_image)
cv2.waitKey(0)
cv2.destroyAllWindows()
