import cv2 as cv
import numpy

def read_input():
    im_number =100
    im_name = "dataset/ball" + "00000" +str(im_number) +".jpg"
    img = cv.imread(im_name)
    ...
#segment the image to 1-foreground(ball -> has motion), 2-background(still image)
def apply_threshold():
    #TODO:apply binary mask
    ...
#take first 5 images, take avg of them to even out/reduce the noise
def remove_background():
    #TODO:get background(mostly black and white), and create folder in output named foreground 
    #go through all 60 images and apply_threshold(), add the processed images to foreground folder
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
def plot_graph():
    #TODO:
    ...

if __name__ == "__main__":
    ...
