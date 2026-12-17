import sys

try:
    import cv2
    from dynamikontrol_toolkit import Camera
    from dynamikontrol import Module
    camera = Camera()
except (ImportError, AttributeError):  # 너무 새 버전(mediapipe 0.10.30 이상, OpenCV 5)이 깔려 있으면 여기서 멈춘다
    print('라이브러리 버전이 맞지 않습니다. Python 3.12 에서 pip install -r requirements.txt 로 다시 설치하세요.')
    sys.exit(1)

if not camera.camera.isOpened():  # 웹캠이 없으면 여기서 끝낸다
    print('카메라를 찾지 못했습니다. 웹캠이 연결되어 있는지, 다른 프로그램이 쓰고 있지 않은지 확인하세요.')
    sys.exit(1)

try:
    module = Module()
except OSError:  # USB 로 모터 모듈을 찾지 못했다
    print('모터 모듈(DynamiKontrol Angle)을 찾지 못했습니다. USB 연결을 확인하세요.')
    camera.camera.release()
    sys.exit(1)

if module.pid != '0001':  # 0001 은 각도 모델(Angle), 0002 는 속도 모델(Speed)
    print('이 예제는 각도 모터(DynamiKontrol Angle)용입니다. 연결된 모듈은 속도 모터(Speed)라서 각도를 바꿀 수 없습니다.')
    module.disconnect()
    camera.camera.release()
    sys.exit(1)

# 모터는 -85도 ~ 85도까지 돌 수 있다. 끝에 부딪히지 않도록 조금 여유를 둔다
MIN_ANGLE, MAX_ANGLE = -80, 80

angle = 0
module.motor.angle(angle)  # 가운데(0도)에서 시작한다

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
            old_angle = angle
            if face.is_located_left():
                angle = angle + 2   # 움직임을 부드럽게 해주기 위해서
            elif face.is_located_right():
                angle = angle - 2

            angle = max(MIN_ANGLE, min(angle, MAX_ANGLE))  # 모터가 돌 수 있는 범위를 넘지 않게 한다
            if angle != old_angle:  # 각도가 바뀌었을 때만 모터에 보낸다
                module.motor.angle(angle)


        camera.show(frame)  # 촬영한 것을 보여준다
except KeyboardInterrupt:
    print('Ctrl+C 를 눌러 멈췄습니다.')
finally:
    try:
        module.motor.angle(0)  # 모터를 가운데(0도)로 돌려놓는다
        module.disconnect()    # 모터 연결을 닫는다
    except OSError:  # 도중에 USB 가 빠졌으면 할 수 없으니 넘어간다
        pass
    camera.camera.release()  # 카메라를 놓아준다
    cv2.destroyAllWindows()  # 창을 닫는다
