from ultralytics import YOLO
import cv2


class WasteDetector:
    def __init__(self, model_path="yolo11n.pt", camera_index=0):
        self.model = YOLO(model_path)
        self.cap = cv2.VideoCapture(camera_index)

        if not self.cap.isOpened():
            raise Exception("Could not open camera.")

    def start(self):
        print("Starting YOLO Detection...")
        print("Press 'q' to quit.")

        while True:
            ret, frame = self.cap.read()

            if not ret:
                break

            results = self.model(frame)

            annotated_frame = results[0].plot()

            cv2.imshow("SemanticWasteAI - YOLO Detection", annotated_frame)

            if cv2.waitKey(1) & 0xFF == ord("q"):
                break

        self.cap.release()
        cv2.destroyAllWindows()


if __name__ == "__main__":
    detector = WasteDetector()
    detector.start()