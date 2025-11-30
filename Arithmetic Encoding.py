import numpy as np


def encode_image(pixels, block_size, probs_limits, float_type='float64'):
    i = 0
    block = []
    blocks = []
    for pixel in pixels:
        i += 1
        block.append(pixel)
        if i % block_size == 0:
            blocks.append(block)
            block = []

    encoded_array = []
    encoded_array_limit = {}
    encoded_number = 0
    start = 0
    end = 0
    t_start = 0
    t_end = 0
    for i in range(len(blocks)):
        start = t_start = probs_limits[blocks[i][0]][0]
        end = t_end = probs_limits[blocks[i][0]][1]
        for pixel in blocks[i]:
            t_start = start + (end-start)*probs_limits[pixel][0]
            t_end = start + (end-start)*probs_limits[pixel][1]
            start = t_start
            end = t_end
        avg = (start+end)/2
        bins = ""
        for j in range(32):
            avg *= 2
            if int(avg) == 1:
                bins += "1"
            else:
                bins += "0"
            avg -= int(avg)

        encoded_array.append(bins[::-1])
        encoded_array_limit[bins] = start, end

    # I do not need to use float type (e.g. .astype(float_type)) because I am saving the encoded "binary" not the float number itself
    encoded_array = np.array(encoded_array)
    np.save("encoded_array.npy", encoded_array)
    print("Encoding: Done!")

import cv2
import numpy as np


def decode_image(encoded_array_name, n, m, block_size, probs_limits, additional_pixels):
    encoded_array = np.load(encoded_array_name+".npy")
    decoded_array = []
    length = encoded_array.shape[0]
    for i in range(length):
        start = t_start = 0
        end = t_end = 1
        encoded_number = encoded_array[i]
        block = 0
        for j in range(32):
            if encoded_number[31-j] == "1":
                block += pow(2, -(j+1))
        for j in range(block_size):
            t_key = block
            if t_start != t_end:
                t_key = (block-t_start)/(t_end-t_start)

            # t_key = round(t_key, )

            prob = 0
            for key in probs_limits.keys():
                # print("K          E             YS")
                # print(t_key)
                # print(probs_limits[key][0])
                # print(probs_limits[key][1])
                if (t_key >= probs_limits[key][0]) and (t_key < probs_limits[key][1]):
                    # print("new key")
                    # print(key)
                    prob = key
                    break
            # print(prob)
            decoded_array.append(prob)
            t_start = start + (end-start)*probs_limits[prob][0]
            t_end = start + (end-start)*probs_limits[prob][1]
            start = t_start
            end = t_end
    while additional_pixels != 0:
        decoded_array.remove(0)
        additional_pixels -= 1

    res = np.array(decoded_array).reshape(n, m)
    cv2.imwrite('result.jpg', res)
    print("Decoding: Done!")
    cv2.imshow('result.jpg', res)
    cv2.waitKey(0)  # waits until a key is pressed
    cv2.destroyAllWindows()  # destroys the window showing image

import cv2
import numpy as np
from collections import Counter

img_path = input("Enter image path: ")
img = cv2.imread(img_path)
block_size = int(input("Enter block size: "))
float_type = input("Enter float type (e.g. 'float16'): ")
n = img.shape[0]
m = img.shape[1]
print("shape of the image: (i.e. ex1.jpeg)")
print(img.shape)
# jsut to be sure that is the image is a grayscale
gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
pixels = np.array(gray.flatten())
# append zeros to be divisible by the block_size
additional_pixels = 0
while pixels.shape[0] % block_size != 0:
    pixels = np.append(pixels, 0)
    additional_pixels += 1

length = pixels.shape[0]
freq = Counter(pixels)
probs = {}
for key in freq.keys():
    probs[key] = freq[key]/length

start = 0
probs_limits = {}
for key in probs.keys():
    probs_limits[key] = start, start+probs[key]
    start += probs[key]

np.save("probabilities.npy", probs_limits)
print("Processing input and calculating probabilities: Done!")
encode_image(pixels, block_size, probs_limits, float_type)
# additonal pixels is zeros to make the array divisible by block_size so I need to handle it in decoding also
decode_image("encoded_array", n, m, block_size,
                    probs_limits, additional_pixels)
