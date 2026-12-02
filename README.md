# yildiz_py

ROS 2 ve Turtlesim kullanarak kaplumbağaya 5 köşeli yıldız çizdiren Python paketi.

## Özellikler
- `go_to_goal` ile `(3.0, 3.0)` başlangıç noktasına gider ve yönü `0°` yapar.
- Çizime başlamadan önce `/clear` servisini çağırarak ekranı temizler.
- 5 kez ileri gidip `144°` sola dönerek 5 köşeli yıldız çizer.
- Kenar uzunluğu için `kenar` parametresi tanımlıdır (varsayılan: `4.0`).

## Kurulum ve Derleme
```bash
cd ~/ros2_ws
colcon build --packages-select yildiz_py
source install/setup.bash
```

## Çalıştırma

1. Birinci terminalde Turtlesim'i başlatın:
```bash
ros2 run turtlesim turtlesim_node
```

2. İkinci terminalde düğümü çalıştırın:
```bash
cd ~/ros2_ws
source install/setup.bash
ros2 run yildiz_py yildiz_cizer
```

### Parametre ile Çalıştırma
Kenar uzunluğunu değiştirmek için:
```bash
ros2 run yildiz_py yildiz_cizer --ros-args -p kenar:=5.0
```

## Ekran Görüntüsü
![Yıldız Çizimi](yildiz.png)
