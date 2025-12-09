import cv2 as cv
import numpy as np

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
#get background(mostly black and white), and create folder in output named foreground 
#go through all 60 images and apply_threshold(), add the processed images to foreground folder
def apply_threshold():
    #TODO:apply binary mask
    ...
#cleaned output
def apply_erosion():
    #TODO: input is foreground folder. to each image apply erosion to reduce the noise.
    ...
def detect_ball():
    #TODO: bound the ball periphary
    ...
def find_center_of_ball():
    #TODO: mark the center as a little red dot
    ...
def plot_graph(center):
    #TODO:
    ...

if __name__ == "__main__":

    background = get_background()
    
    for im_number in range(100, 160):
        img = read_image(im_number)
        thresh = apply_threshold(img, background)
        clean = apply_erosion(thresh)
        ball = detect_ball(clean)
        center = find_center_of_ball(clean)#coordinates for plot graph as array

    plot_graph(center)