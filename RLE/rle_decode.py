def rle_decode(data):
    decoded = ''
    count = ''

    for char in data:
        if char.isdigit():
            count += char  # Build the count as a string
        else:
            decoded += char * int(count)  # Repeat the character 'count' times
            count = ''  # Reset the count for the next sequence

    return decoded


# Example usage
encoded_data = '6A3B2C1D2A'
decoded_data = rle_decode(encoded_data)
print(f"Encoded: {encoded_data}")
print(f"Decoded: {decoded_data}")
