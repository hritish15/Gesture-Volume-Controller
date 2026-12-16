import cv2 as cv
import numpy as np
import mediapipe as mp #for detecting landmarks
from math import hypot #for finding distance between 2 points
from ctypes import cast, POINTER #used to access with system level components (sound)
from comtypes import CLSCTX_ALL #used to access with system level components (sound)
from pycaw.pycaw import AudioUtilities, IAudioEndpointVolume #used to interact with audio system to get and set speaker volume

#Step 1 - initialize webcam

cam = cv.VideoCapture(0)

#step2 to initialize mediapipe for hand detection

mpHands = mp.solutions.hands #initialize hand landmarks
hands = mpHands.Hands() #create oblect for hand landmarks
mpDraw = mp.solutions.drawing_utils #helpbar to draw landmarks on image

#accessing system speaker using pycaw to control volume

devices = AudioUtilities.GetSpeakers()
interface = devices.Activate(IAudioEndpointVolume._iid_, CLSCTX_ALL, None)
volume = cast(interface, POINTER(IAudioEndpointVolume))
min_Volume, max_Volume = volume.GetVolumeRange()[:2] #getting min and max volumes

#start loop to read webcam frames

while True:
    ret, frame = cam.read()
    frame = cv.flip(frame, 1)#flipping frame horizontally(mirror effect)
    img_rgb = cv.cvtColor(frame, cv.COLOR_BGR2RGB)
    results = hands.process(img_rgb) #process frame for hand landmarks
    
    lmList = [] #list to store landmarks on hand

    if results.multi_hand_landmarks: #check if any hand is detected
        for handlandmark in results.multi_hand_landmarks: #loop through each detected hand
            for id, lm in enumerate(handlandmark.landmark): #loop through each landmark
                h, w, c = frame.shape #getting height width and channel of the frame
                cx, cy = int(lm.x * w), int(lm.y * h) #converting landmark to pixel values
                lmList.append([id, cx, cy])

            mpDraw.draw_landmarks(frame, handlandmark, mpHands.HAND_CONNECTIONS) #draw landmarks on frame

    #if landmarks are detected, process further for controlling the volume
    if lmList != []:
        #get coordinates for thumb_tip and index_finger_tip
        x1, y1 = lmList[4][1], lmList[4][2] #thumb tip
        x2, y2 = lmList[8][1], lmList[8][2] #index finger tip

        #drawing circle at thumb and index finger tip
        cv.circle(frame, (x1, y1), 13, (255,0,0), -1)
        cv.circle(frame, (x2, y2), 13, (255,0,0), -1)
        cv.line(frame, (x1, y1), (x2, y2), (0,0,255), 3)

        #calculating distance between thumb and index finger type

        length = hypot(x2 - x1, y2 - y1) #distance calculation

        #step 9 map the hand distance 20 to 100 to the volume range
        
        vol = np.interp(length, [20, 100], [min_Volume, max_Volume])
        volbar = np.interp(length, [0, 100], [400, 150])#volume bar size
        volper = np.interp(length, [0, 100], [0, 100])#volume percentage
        print(vol, int(length)) #print volume level and distance

        #set the system volume based on the mapped volume value
        volume.SetMasterVolumeLevel(vol, None)

        #display the volume bar on the frame
        cv.rectangle(frame, (50,150), (85,400), (0,0,255), 4) #outer box
        cv.rectangle(frame, (50,int(volbar)), (85,400), (0,255,0), -1) #to create volume bar
        cv.putText(frame, f"{int(volper)}%", (10,40), cv.FONT_ITALIC, 1, (0,255,98), 3) #display volume percentage

    cv.imshow("live", frame)

    key = cv.waitKey(1)
    if key == 27:
        break
    
cam.release()
cv.destroyAllWindows()

        
        
        
        
        
