import cv2 as cv
import numpy as np
import os
import matplotlib.pyplot as plt

def read_image(im_number):
    im_name = f"dataset/ball00000{im_number}.jpg"
    img = cv.imread(im_name)
    if img is None:
        print("Couldn't find the image. Image name must be in the form of: ball00000XXX.jpg")
    return img
    

#take first 5 images, take avg of them to even out/reduce the noise
def get_background():
    img_matrix_sum = 0.0
    for im_number in range(100,106):
        im_name = f"dataset/ball00000{im_number}.jpg"
        img = cv.imread(im_name)
        img_matrix_sum += img.astype(np.float32)#to prevent overflow
    avg_background = img_matrix_sum / 5
    result = cv.convertScaleAbs(avg_background)
    return result


#segment the image to 1-foreground(ball -> has motion), 2-background(still image)
def apply_threshold(img, background, im_number):

    #difference between background and current image
    diff = cv.absdiff(img, background)
    cv.imwrite(f"output/diff/diff_{im_number}.jpg", diff)

    #convert to grayscale
    gray = cv.cvtColor(diff, cv.COLOR_BGR2GRAY)
    #i tried values for thresh argument here, binary thresholding
    _, binary = cv.threshold(gray, 35, 255, cv.THRESH_BINARY) #35 gives the best x-coordinat values(less variance)

    return binary

def apply_erosion(foreground):#clean output
    kernel = np.ones((4, 4), np.uint8)  #3 by 3 kernel was giving bad results, 
    eroded = cv.erode(foreground, kernel, iterations=2)     #for example detected_120's center was way off
    dilated = cv.dilate(eroded, kernel, iterations=2)

    return dilated


def find_center_of_ball(clean):
    M = cv.moments(clean)       #calculate image moments to find center of mass

    #check if any white pixels exist (m00 = total white pixel count)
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


def plot_graph(centers):

    # Filter out None values (frames where ball wasn't detected)
    valid_centers = [(i, center) for i, center in enumerate(centers) if center is not None]

    if not valid_centers:
        print("No ball detected in any frame!")
        return

    # Extract data
    frame_numbers = [i for i, _ in valid_centers]
    x_coords = [cx for _, (cx, cy) in valid_centers]
    y_coords = [cy for _, (cx, cy) in valid_centers]

    # Create subplots
    fig, axes = plt.subplots(2, 2, figsize=(12, 10))

    # Plot 1: X vs Frame
    axes[0, 0].plot(frame_numbers, x_coords, 'b-o', markersize=3)
    axes[0, 0].set_xlabel('Frame Number')
    axes[0, 0].set_ylabel('X Coordinate (pixels)')
    axes[0, 0].set_title('Ball X Position Over Time')
    axes[0, 0].set_xlim(left=0)
    axes[0, 0].set_ylim(bottom=0)
    axes[0, 0].grid(True)

    # Plot 2: Y vs Frame
    axes[0, 1].plot(frame_numbers, y_coords, 'r-o', markersize=3)
    axes[0, 1].set_xlabel('Frame Number')
    axes[0, 1].set_ylabel('Y Coordinate (pixels)')
    axes[0, 1].set_title('Ball Y Position Over Time')
    axes[0, 1].set_xlim(left=0)
    axes[0, 1].set_ylim(max(y_coords), 0)  # Y starts from 0 at top (like image)
    axes[0, 1].grid(True)

    # Plot 3: Trajectory (X vs Y)
    axes[1, 0].plot(x_coords, y_coords, 'g-o', markersize=3)
    axes[1, 0].set_xlabel('X Coordinate (pixels)')
    axes[1, 0].set_ylabel('Y Coordinate (pixels)')
    axes[1, 0].set_title('Ball Trajectory')
    axes[1, 0].set_xlim(0, max(x_coords))
    axes[1, 0].set_ylim(max(y_coords), 0)  # Y starts from 0 at top (like image)
    axes[1, 0].grid(True)

    # Plot 4: Y position over time (inverted like image coordinates)
    axes[1, 1].plot(frame_numbers, y_coords, 'r-o', markersize=3)
    axes[1, 1].set_xlabel('Frame Number')
    axes[1, 1].set_ylabel('Y Coordinate (pixels)')
    axes[1, 1].set_title('Ball Y Position (Detailed)')
    axes[1, 1].set_xlim(left=0)
    axes[1, 1].set_ylim(max(y_coords), 0)  # Y starts from 0 at top
    axes[1, 1].grid(True)
    

    plt.tight_layout()
    plt.savefig('output/trajectory_plot.png', dpi=150)
    print("Plot saved to output/trajectory_plot.png")
    plt.show()


def make_video_from_frames(folder, prefix, start_frame, frame_count, output_path, fps=15):
    """Stitch consecutive frames into a video file."""
    frames = []
    for i in range(start_frame, start_frame + frame_count):
        frame_path = os.path.join(folder, f"{prefix}_{i}.jpg")
        if not os.path.exists(frame_path):
            continue
        frame = cv.imread(frame_path)
        if frame is None:
            continue
        frames.append(frame)

    if not frames:
        print(f"No frames found for video: {output_path}")
        return

    height, width = frames[0].shape[:2]
    fourcc = cv.VideoWriter_fourcc(*"mp4v")
    writer = cv.VideoWriter(output_path, fourcc, fps, (width, height))

    for frame in frames:
        writer.write(frame)

    writer.release()
    print(f"Saved video to {output_path}")


if __name__ == "__main__":

    os.makedirs("output/diff", exist_ok=True)
    os.makedirs("output/foreground", exist_ok=True)
    os.makedirs("output/clean", exist_ok=True)
    os.makedirs("output/detected", exist_ok=True)

    background = get_background()
    cv.imwrite(f"output/avg_background.jpg", background)

    centers = [] # coordinats of center of ball

    for im_number in range(100, 160):
        img = read_image(im_number)
        
        thresh = apply_threshold(img, background, im_number)
        clean = apply_erosion(thresh)       
        cv.imwrite(f"output/foreground/thresh_{im_number}.jpg", thresh)
        cv.imwrite(f"output/clean/clean_{im_number}.jpg", clean)

        center = find_center_of_ball(clean)#coordinates for plot graph as array
        centers.append(center)

        #draw ball detection
        if center is not None:
            cx, cy = center
            ball = detect_ball(clean, img, cx, cy)
        else:
            ball = img.copy()  #no ball, detected use original


        cv.imwrite(f"output/detected/detected_{im_number}.jpg", ball)

    plot_graph(centers[6:])#skip first 5 frames

    # export 60 consecutive frames (100-159) from each folder as videos
    #make_video_from_frames("output/diff", "diff", 100, 60, "output/diff_video.mp4")
    #make_video_from_frames("output/foreground", "thresh", 100, 60, "output/foreground_video.mp4")
    #make_video_from_frames("output/clean", "clean", 100, 60, "output/clean_video.mp4")
    #make_video_from_frames("output/detected", "detected", 100, 60, "output/detected_video.mp4")