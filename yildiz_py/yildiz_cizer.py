#!/usr/bi/env python3
import rclpy
from rclpy.node import Node
from geometry_msgs.msg import Twist
from turtlesim.msg import Pose
from std_srvs.srv import Empty
import math
import time

class YildizCizer(Node):
    def __init__(self):
        super().__init__('yildiz_cizer_node')
        
        # Parametreyi tanımla (Varsayılan değer: 4.0)
        self.declare_parameter('kenar', 4.0)
        self.kenar_uzunlugu = self.get_parameter('kenar').get_parameter_value().double_value
        self.get_logger().info(f"Yıldız kenar uzunluğu parametresi: {self.kenar_uzunlugu}")

        # Yayıncı ve Abone tanımları
        self.cmd_vel_pub = self.create_publisher(Twist, '/turtle1/cmd_vel', 10)
        self.pose_sub = self.create_subscription(Pose, '/turtle1/pose', self.pose_callback, 10)
        
        self.current_pose = None
        
        # Kaplumbağanın konum verisi gelene kadar bekle
        self.get_logger().info("Kaplumbağa konumu bekleniyor...")
        while self.current_pose is None and rclpy.ok():
            rclpy.spin_once(self)
            time.sleep(0.1)

        # BONUS: Çizime başlamadan önce /clear servisini çağır
        self.clear_background()

        # Adımları sırayla çalıştır
        self.goreve_basla()

    def pose_callback(self, data):
        self.current_pose = data

    def clear_background(self):
        self.get_logger().info("Ekran temizleniyor (/clear çağrılıyor)...")
        client = self.create_client(Empty, '/clear')
        while not client.wait_for_service(timeout_sec=1.0):
            self.get_logger().info('Ekran temizleme (/clear) servisi bekleniyor...')
        
        req = Empty.Request()
        future = client.call_async(req)
        rclpy.spin_until_future_complete(self, future)
        self.get_logger().info("Ekran başarıyla temizlendi.")

    def go_to_goal(self, x_hedef, y_hedef, tolerans=0.05):
        self.get_logger().info(f"({x_hedef}, {y_hedef}) noktasına gidiliyor...")
        hiz_mesaji = Twist()

        while rclpy.ok():
            rclpy.spin_once(self)
            
            # Mesafe ve Açı hesaplamaları
            x_fark = x_hedef - self.current_pose.x
            y_fark = y_hedef - self.current_pose.y
            mesafe = math.sqrt(x_fark**2 + y_fark**2)

            if mesafe < tolerans:
                break

            hedef_aci = math.atan2(y_fark, x_fark)
            aci_farki = hedef_aci - self.current_pose.theta
            
            # Açıyı -pi ile +pi arasına sıkıştır
            aci_farki = math.atan2(math.sin(aci_farki), math.cos(aci_farki))

            # Basit P (Proportional) kontrolcü
            hiz_mesaji.linear.x = 1.5 * mesafe
            hiz_mesaji.angular.z = 4.0 * aci_farki

            # Hız sınırlandırması
            if hiz_mesaji.linear.x > 2.0:
                hiz_mesaji.linear.x = 2.0

            self.cmd_vel_pub.publish(hiz_mesaji)
            time.sleep(0.01)

        # Durdur
        hiz_mesaji.linear.x = 0.0
        hiz_mesaji.angular.z = 0.0
        self.cmd_vel_pub.publish(hiz_mesaji)
        self.get_logger().info("Hedefe ulaşıldı.")

    def yonel(self, hedef_aci_derece, tolerans=0.01):
        hedef_aci_radyan = math.radians(hedef_aci_derece)
        self.get_logger().info(f"Yön {hedef_aci_derece}° yapılıyor...")
        hiz_mesaji = Twist()

        while rclpy.ok():
            rclpy.spin_once(self)
            aci_farki = hedef_aci_radyan - self.current_pose.theta
            aci_farki = math.atan2(math.sin(aci_farki), math.cos(aci_farki))

            if abs(aci_farki) < tolerans:
                break

            hiz_mesaji.angular.z = 3.0 * aci_farki
            self.cmd_vel_pub.publish(hiz_mesaji)
            time.sleep(0.01)

        hiz_mesaji.angular.z = 0.0
        self.cmd_vel_pub.publish(hiz_mesaji)
        self.get_logger().info("Yönlenme tamamlandı.")

    def duz_git(self, mesafe):
        self.get_logger().info(f"{mesafe} birim ileri gidiliyor...")
        hiz_mesaji = Twist()
        hiz_mesaji.linear.x = 1.0 # Sabit ileri hız
        
        baslangic_x = self.current_pose.x
        baslangic_y = self.current_pose.y
        kat_edilen_mesafe = 0.0

        while kat_edilen_mesafe < mesafe and rclpy.ok():
            self.cmd_vel_pub.publish(hiz_mesaji)
            rclpy.spin_once(self)
            kat_edilen_mesafe = math.sqrt((self.current_pose.x - baslangic_x)**2 + (self.current_pose.y - baslangic_y)**2)
            time.sleep(0.01)

        hiz_mesaji.linear.x = 0.0
        self.cmd_vel_pub.publish(hiz_mesaji)

    def don(self, aci_derece):
        self.get_logger().info(f"{aci_derece}° sola dönülüyor...")
        hiz_mesaji = Twist()
        hiz_mesaji.angular.z = 0.5 # Dönüş hızı (pozitif sola)
        
        baslangic_aci = self.current_pose.theta
        donulen_aci = 0.0
        hedef_aci_radyan = math.radians(aci_derece)

        while abs(donulen_aci) < hedef_aci_radyan and rclpy.ok():
            self.cmd_vel_pub.publish(hiz_mesaji)
            rclpy.spin_once(self)
            
            aci_farki = self.current_pose.theta - baslangic_aci
            # Açı taşmalarını düzelt
            aci_farki = math.atan2(math.sin(aci_farki), math.cos(aci_farki))
            donulen_aci = abs(aci_farki)
            time.sleep(0.01)

        hiz_mesaji.angular.z = 0.0
        self.cmd_vel_pub.publish(hiz_mesaji)

    def goreve_basla(self):
        # ADIM 2: (3.0, 3.0) noktasına git ve yönü 0 derece yap
        self.go_to_goal(3.0, 3.0)
        self.yonel(0.0)
        
        time.sleep(1.0) # Küçük bir bekleme süresi

        # ADIM 3: Yıldız çiz (5 köşeli yıldız: 5 kez kenar git, 144 derece sola dön)
        self.get_logger().info("Yıldız çizimi başlıyor...")
        for i in range(5):
            self.get_logger().info(f"Kenar {i+1}/5 çiziliyor.")
            self.duz_git(self.kenar_uzunlugu)
            time.sleep(0.2)
            self.don(144.0)
            time.sleep(0.2)
            
        self.get_logger().info("Yıldız çizimi tamamlandı! Tebrikler!")

def main(args=None):
    rclpy.init(args=args)
    node = YildizCizer()
    rclpy.shutdown()

if __name__ == '__main__':
    main()
