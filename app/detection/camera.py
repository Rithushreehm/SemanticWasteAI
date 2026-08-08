import cv2

class Camera:
    def __init__(self, camera_index=0):
        self.cap = cv2.VideoCapture(camera_index)

        if not self.cap.isOpened():
            raise Exception("Error: Could not open webcam.")

    def start(self):
        print("Press 'q' to quit.")

        while True:
            ret, frame = self.cap.read()

            if not ret:
                print("Failed to capture frame.")
                break

            cv2.imshow("SemanticWasteAI Camera", frame)

            if cv2.waitKey(1) & 0xFF == ord('q'):
                break

        self.cap.release()
        cv2.destroyAllWindows()


if __name__ == "__main__":
    camera = Camera()
    camera.start()