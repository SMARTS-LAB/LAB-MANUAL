# EXP 7: Line Following with Ultrasonic Obstacle Avoidance of a 4WD Arduino Mobile Robot

## AIM

To program a 4WD Arduino mobile robot to follow a black line using IR line tracking sensors, and to detect obstacles on its path using an HC-SR04 ultrasonic sensor so that the robot stops before colliding with an obstacle and resumes line following once the path is clear.

## PRINCIPLE

This experiment combines IR sensor-based line following with ultrasonic obstacle detection. The IR line tracking sensors guide the robot along the black line, while the ultrasonic sensor, mounted on a servo motor at the front of the robot, continuously measures the distance to any object ahead.

The HC-SR04 ultrasonic sensor works on the time-of-flight principle. A 10 µs pulse on the TRIG pin causes the sensor to emit an ultrasonic burst at 40 kHz. The ECHO pin then stays HIGH for the time taken by the sound wave to travel to the object and back. The distance is calculated as Distance = (Time × Speed of sound) / 2. With the speed of sound taken as 343 m/s (0.0343 cm/µs), this reduces to Distance (cm) ≈ Time (µs) / 58.

The servo motor is set to 90° so that the ultrasonic sensor faces straight ahead along the line. In every control cycle, the distance is measured first. If an obstacle is detected within the safe distance of 20 cm, the robot stops and waits. Once the obstacle is removed, the robot resumes line following using the same left–middle–right sensor logic as in the previous experiment. A timeout is used in pulseIn() so that the program does not block when no echo is received.

## MATERIALS REQUIRED

- 4WD Arduino Smart Robot Car (Arduino Uno with sensor shield)
- Three-channel IR line tracking sensor module
- HC-SR04 ultrasonic sensor mounted on an SG90 servo motor
- Motor driver module and four DC geared motors
- Battery pack
- USB cable
- Black insulation tape for the track
- Obstacle (box or any solid object)
- Laptop/Desktop

## SOFTWARE USED

- Arduino IDE
- Servo library
- Serial Monitor

## PROCEDURE

**Step 1: Verify the Hardware Connections**

**Explanation**

In addition to the IR sensor and motor driver connections used in the previous experiment, the ultrasonic sensor's ECHO pin is connected to A4 and TRIG pin to A5, and the servo motor signal wire is connected to digital pin 3. The ultrasonic sensor is mounted on the servo at the front of the robot.

![Figure](images/record/image40.jpg)

**Step 2: Write the Line Following and Obstacle Avoidance Program**

**Code**

```cpp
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
```

**Explanation**

The Servo library is included to control the servo motor. The pin definitions for the IR sensors and the motor driver are the same as in the previous experiment, and the ECHO, TRIG, and servo pins are added. The safe stopping distance is set to 20 cm.

The getDistance() function sends a 10 µs trigger pulse, measures the echo pulse width using pulseIn() with a 20 ms timeout, and converts it to centimetres by dividing by 58. If no echo is received, a large value (400 cm) is returned, indicating that the path is clear.

In setup(), the sensor and motor pins are configured, and the servo is turned to 90° so that the sensor faces forward. In loop(), the distance is measured first. If it is less than or equal to 20 cm, the robot stops, prints the distance on the Serial Monitor, and skips the line following logic. Otherwise, the robot follows the line: forward when the middle sensor detects the line, right or left when a side sensor detects it, and stop when no sensor detects it. The turns are non-blocking, so the distance is checked in every cycle, even while turning.

**Step 3: Upload the Program**

**Command**

```text
Tools → Board → Arduino Uno
Tools → Port → (COM port of the robot)
Sketch → Upload
```

**Explanation**

The board and port are selected, and the program is compiled and uploaded to the Arduino Uno. The USB cable is then disconnected and the robot is powered using the battery pack.

**Step 4: Run the Robot and Place an Obstacle on the Line**

**Explanation**

The robot is placed on the black line track and switched on, and it follows the line as in the previous experiment. An obstacle is then placed on the line in front of the robot. When the measured distance falls to 20 cm or less, the robot stops before reaching the obstacle. When the obstacle is removed, the robot automatically resumes following the line.

![Figure](images/record/image41.jpg)

## RESULT

The line following and obstacle avoidance program was written and uploaded to the 4WD Arduino mobile robot. The robot followed the black line using the three IR sensors, while the servo-mounted ultrasonic sensor continuously measured the distance ahead. When an obstacle was placed on the line, the robot stopped at a safe distance of about 20 cm, and it resumed line following once the obstacle was removed. The experiment demonstrated the integration of IR line tracking and ultrasonic obstacle detection for safe autonomous navigation.

| **Evaluation Rubrics** | | |
| :-: | :-: | :-: |
| **Objective (s)/ Tools Required/ Procedure** | **01** | |
| **Conducting Experiments / Data Collection / Calculation** | **05** | |
| **Results** | **01** | |
| **Inference / Understanding / Quiz** | **03** | |
| **Total** | **10** | |
| **Faculty Signature with Date** | | |

## RUN IT YOURSELF

**Runs on:** the PC with the Arduino IDE, uploading to the UNO car. Needs the ultrasonic sensor on its servo (kit add-on). No ROS.

**Files for this experiment:** [`07-line-follow-obstacle-avoidance/`](./)

| Sketch | What it is |
|---|---|
| `line_follow_obstacle_avoid/` | The sketch used in this record: line following, stop at 20 cm, look left/right with the servo |
| `pid_version/Line_Follow_Obstacle_Avoid_Car/` | A later PID line follower with an avoidance state machine. Compiled; **not yet run on the car** |
| `pid_version/Hardware_Test/` | Serial-menu test of each motor and sensor, to run before either sketch |

| Part | Pins (record sketch) |
|---|---|
| IR sensors L / M / R | D2 / D4 / D10 |
| Motor driver | ENA D6, ENB D5, IN1 D7, IN2 D8, IN3 D9, IN4 D11 |
| Ultrasonic ECHO / TRIG | A4 / A5 |
| Servo | D3 |

1. Arduino IDE: the **Servo** library is built in. Open `line_follow_obstacle_avoid/line_follow_obstacle_avoid.ino`.
2. Board **Arduino Uno**, the car's port, **Upload** (battery off), then battery on, car on the line.
3. Put a box on the line: the car stops at about 20 cm (`safeDistance`), then follows the sketch's avoidance routine.

### If it does not work

| Symptom | Fix |
|---|---|
| Distance always 0 | ECHO/TRIG wires swapped, or nothing in range |
| Servo jitters / board resets | Battery low: the servo and motors share the supply |
| Hits the obstacle | Raise `safeDistance` or lower `carSpeed` |

### VIVA QUESTIONS

1. How does the ultrasonic sensor compute distance? What does a reading of 0 mean?
2. Why mount the ultrasonic sensor on a servo?
3. What does each of Kp, Ki and Kd do in the PID version, and what symptom shows each is wrong?
4. Why must the two vendor sketches' pin mappings not be mixed?
5. Compare this controller with the ROS obstacle-avoidance node in Experiment 4.

<div class="pagebreak"></div>
