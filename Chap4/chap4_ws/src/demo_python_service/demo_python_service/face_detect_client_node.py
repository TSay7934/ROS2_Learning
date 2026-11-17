import rclpy
from rclpy.node import Node
from chap4_interfaces.srv import FaceDetector
from sensor_msgs.msg import Image
from ament_index_python.packages import get_package_share_directory
from cv_bridge import CvBridge
from rcl_interfaces.srv import SetParameters
from rcl_interfaces.msg import Parameter, ParameterValue, ParameterType
import cv2

class FaceDetectorClient(Node):
    def __init__(self):
        super().__init__('face_detect_client')
        self.client = self.create_client(FaceDetector, '/face_detect')
        self.bridge = CvBridge()
        self.rena_image_path = get_package_share_directory('demo_python_service')+'/resource/rena.jpeg'
        self.image = cv2.imread(self.rena_image_path)
    
    def send_request(self):
        while self.client.wait_for_service(timeout_sec=1.0) is False:
            self.get_logger().info(f'Waiting for Serviec Online...')
        
        request = FaceDetector.Request()
        request.image = self.bridge.cv2_to_imgmsg(self.image)
        
        future = self.client.call_async(request)
        rclpy.spin_until_future_complete(self, future)

        response = future.result()
        self.get_logger().info(f'Received Response: {response.number} Faces, {response.use_time} Time Cost')
        # self.show_face_locations(response)

    def call_set_parameters(self, parameters):
        client = self.create_client(
            SetParameters, '/face_detection_node/set_parameters'
        )
        while not client.wait_for_service(timeout_sec=1.0):
            self.get_logger().info('Waiting Online...')
        
        request = SetParameters.Request()
        request.parameters = parameters

        future = client.call_async(request=request)
        rclpy.spin_until_future_complete(self, future=future)
        response = future.result()
        return response

    def update_detect_model(self, model):
        param = Parameter()
        param.name = "face_locations_model"

        new_model_value = ParameterValue()
        new_model_value.type = ParameterType.PARAMETER_STRING
        new_model_value.string_value = model
        param.value = new_model_value
        response = self.call_set_parameters([param])
        for result in response.results:
            if result.successful:
                self.get_logger().info(f'Parameter{param.name} Set: {model}')
            else:
                self.get_logger().info(f'Parameter Set Failed: {result.reason}')
    
    def send_request2(self):
        while self.client.wait_for_service(timeout_sec=1.0) is False:
            self.get_logger().info(f'Waiting for Serviec Online...')
        
        request = FaceDetector.Request()
        request.image = self.bridge.cv2_to_imgmsg(self.image)

        future = self.client.call_async(request)
        def request_callback(result_future):
            response = result_future.result()
            self.get_logger().info(f'Received Response: {response.number} Faces, {response.use_time} Time Cost')
            self.show_face_locations(response)
        future.add_done_callback(request_callback)

    def show_face_locations(self, response):
        for i in range(response.number):
            top = response.top[i]
            right = response.right[i]
            bottom = response.bottom[i]
            left = response.left[i]
            cv2.rectangle(self.image, (left, top), (right, bottom), (255, 255, 0), 2)
        cv2.imshow('Face Detection Result', self.image)
        cv2.waitKey(0)

def main(args=None):
    rclpy.init(args=args)
    face_detect_client = FaceDetectorClient()
    face_detect_client.update_detect_model('hog')
    face_detect_client.send_request()
    face_detect_client.update_detect_model('cnn')
    face_detect_client.send_request()
    rclpy.spin(face_detect_client)
    rclpy.shutdown()



