#Run the program

import argparse
import field_mapping from field_homography

"""
Takes 
-Video feed of a baseball game. Designed for bird's eye view camera in stage 1. Multiple camera support will come in stage 3
"""

def main():
    args = get_args()
    homography = field_mapping(args[0])


    



def get_args():

    parser = argparse.ArgumentParser(description="Gather Video to be used. Temporary, for an app upload will do.")
    parser.add_argument("path", type=str, help="Full path to the video file")

    args = parser.parse_args()
    return args 

if __name__ == "__main__":
    main()