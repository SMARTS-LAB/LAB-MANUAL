#include <Servo.h>

//Line Tracking IO define
#define LT_R !digitalRead(10)
#define LT_M !digitalRead(4)
#define LT_L !digitalRead(2)

//Motor driver pins
#define ENB 5
#define IN1 7
#define IN2 8
#define IN3 9
#define IN4 11
#define ENA 6

//Ultrasonic sensor and servo pins
#define ECHO A4
#define TRIG A5
#define SERVO_PIN 3

#define carSpeed 150
#define safeDistance 20   // stopping distance in cm

Servo myservo;

void forward(){
  analogWrite(ENA, carSpeed);
  analogWrite(ENB, carSpeed);
  digitalWrite(IN1, LOW);
  digitalWrite(IN2, HIGH);
  digitalWrite(IN3, HIGH);
  digitalWrite(IN4, LOW);
  Serial.println("go forward!");
}

void left(){
  analogWrite(ENA, carSpeed);
  analogWrite(ENB, carSpeed);
  digitalWrite(IN1, LOW);
  digitalWrite(IN2, HIGH);
  digitalWrite(IN3, LOW);
  digitalWrite(IN4, HIGH);
  Serial.println("go left!");
}

void right(){
  analogWrite(ENA, carSpeed);
  analogWrite(ENB, carSpeed);
  digitalWrite(IN1, HIGH);
  digitalWrite(IN2, LOW);
  digitalWrite(IN3, HIGH);
  digitalWrite(IN4, LOW);
  Serial.println("go right!");
}

void stop(){
  digitalWrite(ENA, LOW);
  digitalWrite(ENB, LOW);
  Serial.println("Stop!");
}

//Measure the distance (cm) to the object in front of the robot
int getDistance(){
  digitalWrite(TRIG, LOW);
  delayMicroseconds(2);
  digitalWrite(TRIG, HIGH);
  delayMicroseconds(10);
  digitalWrite(TRIG, LOW);
  long duration = pulseIn(ECHO, HIGH, 20000);   // 20 ms timeout
  if (duration == 0) {
    return 400;                                  // no echo: path is clear
  }
  return (int)(duration / 58);                   // time (us) to distance (cm)
}

void setup(){
  Serial.begin(9600);
  pinMode(ECHO, INPUT);
  pinMode(TRIG, OUTPUT);
  pinMode(IN1, OUTPUT);
  pinMode(IN2, OUTPUT);
  pinMode(IN3, OUTPUT);
  pinMode(IN4, OUTPUT);
  pinMode(ENA, OUTPUT);
  pinMode(ENB, OUTPUT);
  myservo.attach(SERVO_PIN);
  myservo.write(90);          // point the ultrasonic sensor straight ahead
  delay(500);
}

void loop() {
  int distance = getDistance();

  //Obstacle on the line: stop and wait until it is removed
  if (distance <= safeDistance) {
    stop();
    Serial.print("Obstacle detected at ");
    Serial.print(distance);
    Serial.println(" cm");
    return;
  }

  //Path clear: follow the black line
  if(LT_M){
    forward();
  }
  else if(LT_R) {
    right();
  }
  else if(LT_L) {
    left();
  }
  else {
    // If no sensors (Middle, Right, or Left) see the black line, stop the car
    stop();
  }
}
