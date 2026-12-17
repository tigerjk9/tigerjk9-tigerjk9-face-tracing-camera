import sys

try:
    import cv2
    from dynamikontrol_toolkit import Camera
    camera = Camera()
except (ImportError, AttributeError):  # 너무 새 버전(mediapipe 0.10.30 이상, OpenCV 5)이 깔려 있으면 여기서 멈춘다
    print('라이브러리 버전이 맞지 않습니다. Python 3.12 에서 pip install -r requirements.txt 로 다시 설치하세요.')
    sys.exit(1)

if not camera.camera.isOpened():  # 웹캠이 없으면 여기서 끝낸다
    print('카메라를 찾지 못했습니다. 웹캠이 연결되어 있는지, 다른 프로그램이 쓰고 있지 않은지 확인하세요.')
    sys.exit(1)

print('ESC 키를 누르면 끝납니다.')

window_seen = False  # 창이 한 번이라도 보였는지 기억한다

try:
    while camera.is_opened():  #카메라가 열려있을 때 무한반복
        # 창의 X 버튼으로 닫았으면 끝낸다 (창이 한 번 보인 뒤에만 확인한다)
        try:
            visible = cv2.getWindowProperty('Window', cv2.WND_PROP_VISIBLE)
        except cv2.error:
            visible = 0
        if visible >= 1:
            window_seen = True
        elif window_seen:
            break

        frame = camera.get_frame()

        # 복사본을 넘긴다. 원본을 넘기면 OpenCV 4.9 이상에서 얼굴을 그리다가 오류가 난다
        face = camera.detect_face(frame.copy())   # 얼굴 탐지

        if face:
            if face.is_located_left():
                print('left')
            elif face.is_located_right():
                print('right')


        camera.show(frame)  # 촬영한 것을 보여준다
except KeyboardInterrupt:
    print('Ctrl+C 를 눌러 멈췄습니다.')
finally:
    camera.camera.release()  # 카메라를 놓아준다
    cv2.destroyAllWindows()  # 창을 닫는다
