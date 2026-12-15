def rle_encode(data):
    encoding = ''
    prev_char = ''
    count = 1

    if not data:
        return ''

    for char in data:
        if char != prev_char:
            if prev_char:
                encoding += str(count) + prev_char
            count = 1
            prev_char = char
        else:
            count += 1
    encoding += str(count) + prev_char
    return encoding


data = "AAAAAABBBCCDAA"
encoded_data = rle_encode(data)
print("RLE Encoded Data:", encoded_data)
