import cv2 as cv
import numpy as np
import os

def read_image(im_number):
    im_name = f"dataset/ball00000{im_number}.jpg"
    img = cv.imread(im_name)
    if img is None:
        print("Couldn't find the image. Image name must be in the form of: ball00000XXX.jpg")
    return img
    
#take first 5 images, take avg of them to even out/reduce the noise
def get_background():
    img_matrix_sum
    for im_number in range(100,106):
        im_name = f"dataset/ball00000{im_number}.jpg"
        img = cv.imread(im_name)
        img_matrix_sum += img.astype(np.float32)#to prevent overlow
    avg_background = img_matrix_sum / 5
    result = cv.convertScaleAbs(avg_background)
    return result

#segment the image to 1-foreground(ball -> has motion), 2-background(still image)
def apply_threshold(img, background):

    #difference between background and current image
    diff = cv.absdiff(img, background)
    #convert to grayscale
    gray = cv.cvtColor(diff, cv.COLOR_BGR2GRAY)
    #apply binary threshold to create mask (foreground=white, background=black)
    _, binary = cv.threshold(gray, 30, 255, cv.THRESH_BINARY)

    return binary

#cleaned output
def apply_erosion(foreground):

    kernel = np.ones((3, 3), np.uint8)
    eroded = cv.erode(foreground, kernel, iterations=2)
    dilated = cv.dilate(eroded, kernel, iterations=2)

    return dilated


def detect_ball(clean):
    #TODO: bound the ball periphary, also mark the center with red dot 
    ...

def find_center_of_ball(clean):
    #TODO: take the coordinat of center, return it to detect_ball
    return center
    ...
def plot_graph(center):
    #TODO:
    ...

if __name__ == "__main__":

    os.makedirs("output/foreground", exist_ok=True)
    os.makedirs("output/clean", exist_ok=True)
    os.makedirs("output/detected", exist_ok=True)


    background = get_background()
    
    for im_number in range(100, 160):
        img = read_image(im_number)
        thresh = apply_threshold(img, background)
        clean = apply_erosion(thresh)
        ball = detect_ball(clean)
        center = find_center_of_ball(clean)#coordinates for plot graph as array

    plot_graph(center)