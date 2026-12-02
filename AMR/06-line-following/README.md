# EXP 6: IR Sensor-Based Line Following of a 4WD Arduino Mobile Robot

## AIM

To program a 4WD Arduino mobile robot to autonomously follow a black line on a light-coloured floor using a three-channel infrared (IR) line tracking sensor module and an L298N-type motor driver.

## PRINCIPLE

Line following is one of the simplest forms of autonomous navigation, in which a robot follows a predefined path marked on the floor. An IR line tracking sensor consists of an infrared LED and a photodiode/phototransistor. Light-coloured surfaces reflect most of the infrared light back to the receiver, while a black line absorbs it. The sensor output therefore changes depending on whether it is above the line or the floor.

The robot uses three IR sensors (left, middle, and right) mounted under the front of the chassis and connected to digital pins 2, 4, and 10 of the Arduino. Each reading is inverted (!digitalRead) so that a value of 1 indicates that the sensor is above the black line.

The four DC motors are driven through a dual H-bridge motor driver. The ENA and ENB pins receive PWM signals (analogWrite) to set the motor speed, and the IN1–IN4 pins set the direction of rotation of the left and right motor pairs. The robot turns by rotating the wheels on both sides in opposite directions (differential/skid steering).

The control logic is as follows: if the middle sensor detects the line, the robot moves forward; if the right sensor detects the line, the robot turns right until the line is centred again; if the left sensor detects the line, the robot turns left; and if no sensor detects the line, the robot stops.

## MATERIALS REQUIRED

- 4WD Arduino Smart Robot Car (Arduino Uno with sensor shield)
- Three-channel IR line tracking sensor module
- Motor driver module and four DC geared motors
- Battery pack
- USB cable
- Black insulation tape for the track
- Laptop/Desktop

## SOFTWARE USED

- Arduino IDE
- Serial Monitor

## PROCEDURE

**Step 1: Verify the Hardware Connections**

**Explanation**

The robot chassis, motors, battery pack, and Arduino board with the sensor shield are checked. The left, middle, and right IR sensors are connected to digital pins 2, 4, and 10. The motor driver is connected to ENA (pin 6), ENB (pin 5), IN1 (pin 7), IN2 (pin 8), IN3 (pin 9), and IN4 (pin 11).

![Figure](images/record/image38.jpg)

**Step 2: Prepare the Track**

**Explanation**

A closed path with straight sections and curves is made on the light-coloured floor using black insulation tape. The width of the tape is sufficient for the middle sensor to detect the line while the side sensors remain on the floor when the robot is centred.

**Step 3: Configure the Arduino IDE**

**Command**

```text
Tools → Board → Arduino Uno
Tools → Port → (COM port of the robot)
```

**Explanation**

The robot is connected to the laptop using the USB cable. In the Arduino IDE, the board type and the communication port are selected so that the program can be uploaded to the robot's Arduino Uno.

**Step 4: Write the Line Following Program**

**Code**

```cpp
//Line Tracking IO define
#define LT_R !digitalRead(10)
#define LT_M !digitalRead(4)
#define LT_L !digitalRead(2)

#define ENB 5
#define IN1 7
#define IN2 8
#define IN3 9
#define IN4 11
#define ENA 6

#define carSpeed 150

void back(){
  analogWrite(ENA, carSpeed);
  analogWrite(ENB, carSpeed);
  digitalWrite(IN1, HIGH);
  digitalWrite(IN2, LOW);
  digitalWrite(IN3, LOW);
  digitalWrite(IN4, HIGH);
  Serial.println("go forward!");
}

void forward(){
  analogWrite(ENA, carSpeed);
  analogWrite(ENB, carSpeed);
  digitalWrite(IN1, LOW);
  digitalWrite(IN2, HIGH);
  digitalWrite(IN3, HIGH);
  digitalWrite(IN4, LOW);
  Serial.println("go back!");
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

void setup(){
  Serial.begin(9600);
}

void loop() {
  if(LT_M){
    forward();
  }
  else if(LT_R) {
    right();
    while(LT_R);
  }
  else if(LT_L) {
    left();
    while(LT_L);
  }
  else {
    // If no sensors (Middle, Right, or Left) see the black line, stop the car
    stop();
  }
}
```

**Explanation**

The #define statements assign the IR sensor inputs and the motor driver pins, and set the motor speed (carSpeed = 150 out of 255). The functions forward(), back(), left(), right(), and stop() set the direction pins and the PWM speed for each motion; the Serial.println() calls print the current motion for monitoring.

In loop(), the middle sensor is checked first, and the robot moves forward while it is above the line. If the right sensor detects the line, the robot turns right, and the while(LT_R); statement keeps it turning until the right sensor leaves the line. The left turn works in the same way. If none of the sensors detects the line, the robot stops.

**Step 5: Upload the Program**

**Command**

```text
Sketch → Verify/Compile
Sketch → Upload
```

**Explanation**

The program is compiled to check for errors and then uploaded to the Arduino Uno. After uploading, the USB cable is disconnected and the robot is powered using the battery pack.

**Step 6: Run the Robot on the Track**

**Explanation**

The robot is placed on the track with the middle sensor above the black line and switched on. The robot moves forward along the straight sections and corrects its direction at the curves by turning left or right whenever a side sensor detects the line.

![Figure](images/record/image39.jpg)

## RESULT

The line following program was written and uploaded to the 4WD Arduino mobile robot. Using the three IR sensors, the robot detected the black line, moved forward when the line was under the middle sensor, and turned left or right to correct its path when the line was detected by a side sensor. The robot successfully followed the black line track, including the curved sections, demonstrating IR sensor-based autonomous line following.

| **Evaluation Rubrics** | | |
| :-: | :-: | :-: |
| **Objective (s)/ Tools Required/ Procedure** | **01** | |
| **Conducting Experiments / Data Collection / Calculation** | **05** | |
| **Results** | **01** | |
| **Inference / Understanding / Quiz** | **03** | |
| **Total** | **10** | |
| **Faculty Signature with Date** | | |

## RUN IT YOURSELF

**Runs on:** the PC with the Arduino IDE (Windows or Linux), uploading to the UNO on the 4WD car over USB. No ROS.

**Files for this experiment:** [`06-line-following/Line_tracking_car/Line_tracking_car.ino`](./Line_tracking_car/Line_tracking_car.ino) (the kit's line-tracking sketch, as used in the record).

| Part | Pins |
|---|---|
| IR line sensors L / M / R | D2 / D4 / D10 (read inverted: `!digitalRead`) |
| Motor driver | ENA D6, ENB D5, IN1 D7, IN2 D8, IN3 D9, IN4 D11 |

1. Install the [Arduino IDE](https://www.arduino.cc/en/software). Open `Line_tracking_car/Line_tracking_car.ino` (the IDE needs the sketch inside a folder of the same name, which this repo already does).
2. **Tools → Board → Arduino Uno**, **Tools → Port →** the car's COM / `/dev/ttyUSB*` port.
3. **Upload** with the car's battery switch **off** (USB powers the board), then switch the battery on and put the car on the black line.
4. Open **Serial Monitor** at 9600 baud to see `go forward!` / `go left!` / `go right!`.

**Tuning:** `carSpeed` (150 of 255) sets speed. Turn the potentiometers on the IR board until each LED lights only over the black line.

### If it does not work

| Symptom | Fix |
|---|---|
| Upload fails / port missing | Install the CH340 USB driver; close the Serial Monitor; try another cable |
| Car turns the wrong way | Swap the motor wires on one side, or swap IN1/IN2 in the sketch |
| Loses the line on curves | Lower `carSpeed`; adjust the IR sensitivity |

### VIVA QUESTIONS

1. How does an IR reflectance sensor tell black from white?
2. What does the car do when all three sensors see white, and why?
3. Why does a lower speed follow sharp curves better?
4. How would a PID controller improve on this bang-bang logic? (see Experiment 7)

<div class="pagebreak"></div>
