from machine import Pin, PWM
from math import sin, radians
import time

class motor:
    def __init__(self, pin1, pin2, pin_pwm):
        self.p1=Pin(pin1, Pin.OUT)
        self.p2=Pin(pin2, Pin.OUT)
        self.pwm=PWM(Pin(pin_pwm), freq=1000)
        self.max_duty=1023
        self.min_duty=512
        self.p1.off()
        self.p2.off()
        
    def test(self, dir: 1 | 2):
        if dir == 1:
            self.p1.on()
            self.p2.off()
        if dir == 2:
            self.p1.off()
            self.p2.on()
        for x in range(440,1024):
            self.pwm.duty(x)
            print(x)
            time.sleep(0.05)
    def forward(self):
        self.p1.on()
        self.p2.off()
    def backward(self):
        self.p1.off()
        self.p2.on()

    def speed(self,speed):
        if speed > 0:
            self.forward()
        elif speed < 0:
            self.backward()
        else:
            self.pwm.duty(0)
            return
        # Converte de 0–1 para faixa 512–1023
        duty = int(self.min_duty + (abs(speed) * (self.max_duty - self.min_duty)))
        self.pwm.duty(duty)
        
    def stop(self):
        self.p1.off()
        self.p2.off()
        
class omnidirecional:
    def __init__(self,esquerdo_superior, direito_superior, esquerdo_inferior, direito_inferior):
        self.m1=esquerdo_superior
        self.m2=direito_superior
        self.m3=esquerdo_inferior
        self.m4=direito_inferior
        self.diagonal_forward=self.diagonal_f(self)
        self.diagonal_backward=self.diagonal_f(self)
        self.concerning_backward=self.concerning_b(self)
        self.concerning_forward=self.concerning_f(self)
        self.axis_forward=self.rear_axis_f(self)
        self.axis_backward=self.rear_axis_b(self)
        
        
    def move(self, left, right, leftb, rightb):
        self.m1.speed(left)
        self.m2.speed(right)
        self.m3.speed(leftb)
        self.m4.speed(rightb)
        
    def speed(self,speed):
        self.m1.speed(speed)
        self.m2.speed(speed)
        self.m3.speed(speed)
        self.m4.speed(speed)
    def forward(self):
        self.m1.forward()
        self.m2.forward()
        self.m3.forward()
        self.m4.forward()
    def backward(self):
        self.m1.backward()
        self.m2.backward()
        self.m3.backward()
        self.m4.backward()
    def sideway_right(self):
        self.m1.forward()
        self.m2.backward()
        self.m3.backward()
        self.m4.forward()
    def sideway_left(self):
        self.m1.backward()
        self.m2.forward()
        self.m3.forward()
        self.m4.backward()
    def turn_left(self):
        self.m1.backward()
        self.m2.forward()
        self.m3.backward()
        self.m4.forward()  
    def turn_right(self):
        self.m1.forward()
        self.m2.backward()
        self.m3.forward()
        self.m4.backward()
        
    def custom_angle(self, angle=0, power=1.0):
        """
        Move o robô em um ângulo (0° = frente, 90° = direita, etc.)
        power = 0 a 1 (velocidade)
        """
        rad = radians(angle)

            # Velocidade de cada roda (lógica de movimento)
        v1 = sin(rad + radians(45))
        v2 = sin(rad - radians(45))
        v3 = -sin(rad + radians(45))
        v4 = -sin(rad - radians(45))

            # Normalização
        max_v = max(abs(v1), abs(v2), abs(v3), abs(v4))
        if max_v == 0:
            max_v = 1

        v1 = (v1 / max_v) * power
        v2 = (v2 / max_v) * power
        v3 = (v3 / max_v) * power
        v4 = (v4 / max_v) * power

        self.m1.speed(v1)
        self.m2.speed(v2)
        self.m3.speed(v3)
        self.m4.speed(v4)
        print(f"Ângulo {angle}° → M1:{v1:.2f}, M2:{v2:.2f}, M3:{v3:.2f}, M4:{v4:.2f}") 

    class rear_axis_forward:
        def __init__(self,parent):
            self.m1=parent.m1
            self.m2=parent.m2
            self.m3=parent.m3
            self.m4=parent.m4
        def left(self):
            self.m1.backward()
            self.m2.forward()
            self.m3.stop()
            self.m4.stop()
        def right(self):
            self.m1.backward()
            self.m2.forward()
            self.m3.stop()
            self.m4.stop()
    class rear_axis_backward:
        def __init__(self,parent):
            self.m1=parent.m1
            self.m2=parent.m2
            self.m3=parent.m3
            self.m4=parent.m4
        def left(self):
            self.m1.stop()
            self.m2.stop()
            self.m3.backward()
            self.m4.forward()
        def right(self):
            self.m1.stop()
            self.m2.stop()
            self.m3.forward()
            self.m4.backward()
            
    class diagonal_f:
        def __init__(self,parent):
            self.m1=parent.m1
            self.m2=parent.m2
            self.m3=parent.m3
            self.m4=parent.m4
        def left(self):
            self.m1.stop()
            self.m2.forward()
            self.m3.forward()
            self.m4.stop()
        def right(self):
            self.m1.forward()
            self.m2.stop()
            self.m3.stop()
            self.m4.forward()
    class diagonal_b:
        def __init__(self,parent):
            self.m1=parent.m1
            self.m2=parent.m2
            self.m3=parent.m3
            self.m4=parent.m4
        def left(self):
            self.m1.stop()
            self.m2.backward()
            self.m3.backward()
            self.m4.stop()
        def right(self):
            self.m1.backward()
            self.m2.stop()
            self.m3.stop()
            self.m4.backward()
    class concerning_b:
        def __init__(self,parent):
            self.m1=parent.m1
            self.m2=parent.m2
            self.m3=parent.m3
            self.m4=parent.m4
        def right(self):
            self.m1.backward()
            self.m2.stop()
            self.m3.backward()
            self.m4.stop()
        def left(self):
            self.m1.stop()
            self.m2.backward()
            self.m3.stop()
            self.m4.backward()
    class concerning_f:
        def __init__(self,parent):
            self.m1=parent.m1
            self.m2=parent.m2
            self.m3=parent.m3
            self.m4=parent.m4
        def right(self):
            self.m1.forward()
            self.m2.stop()
            self.m3.forward()
            self.m4.stop()
        def left(self):
            self.m1.stop()
            self.m2.forward()
            self.m3.stop()
            self.m4.forward()     
    def stop(self):
        self.m1.stop()
        self.m2.stop()
        self.m3.stop()
        self.m4.stop()