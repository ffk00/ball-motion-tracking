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


def find_center_of_ball(clean):
    #calculate image moments to find center of mass
    M = cv.moments(clean)

    # Check if any white pixels exist (m00 = total white pixel count)
    if M['m00'] != 0:
        cx = int(M['m10'] / M['m00'])  #x-coordinate
        cy = int(M['m01'] / M['m00'])  #y-coordinate
        return cx, cy
    else:
        return None

def detect_ball(clean, original_img, cx, cy):
    output = original_img.copy()

    if cx is not None and cy is not None:
        #find contours to get ball boundary
        contours, _ = cv.findContours(clean, cv.RETR_EXTERNAL, cv.CHAIN_APPROX_SIMPLE)

        if len(contours) > 0:
            #should be the ball
            largest_contour = max(contours, key=cv.contourArea)

            #draw bounding circle around the ball
            (x, y), radius = cv.minEnclosingCircle(largest_contour)
            cv.circle(output, (int(x), int(y)), int(radius), (0, 255, 0), 2)

            #mark center with red dot
            cv.circle(output, (cx, cy), 5, (0, 0, 255), -1)

    return output

def plot_graph(center):
    #TODO:
    ...

if __name__ == "__main__":

    os.makedirs("output/foreground", exist_ok=True)
    os.makedirs("output/clean", exist_ok=True)
    os.makedirs("output/detected", exist_ok=True)

    background = get_background()
    centers = [] # coordinats of center of ball
    
    for im_number in range(100, 160):
        img = read_image(im_number)
        
        thresh = apply_threshold(img, background)
        clean = apply_erosion(thresh)       
        cv.imwrite(f"output/foreground/thresh_{im_number}.jpg", thresh)
        cv.imwrite(f"output/clean/clean_{im_number}.jpg", clean)

        center = find_center_of_ball(clean)#coordinates for plot graph as array
        centers.append(center)

        # Draw ball detection (unpack center if found)
        if center is not None:
            cx, cy = center
            ball = detect_ball(clean, img, cx, cy)
        else:
            ball = img.copy()  # No ball detected, use original


        cv.imwrite(f"output/detected/detected_{im_number}.jpg", ball)

    plot_graph(center)