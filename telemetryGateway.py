import board
import adafruit_dht
import time
import json
import requests
import paho.mqtt.client as mqtt

pi_url = ""
interval = 60

REQUEST_LIVE_TELEMETRY_TOPIC = "mqtt/request/liveTelemetry"

class DHT22Sensor:
    def __init__(self, pin=board.D4):
        self.dht22_sensor = adafruit_dht.DHT22(pin)
        self.temperature = None
        self.humidity = None

    def read_telemetry(self):
        try:
            temp = self.dht22_sensor.temperature
            hum = self.dht22_sensor.humidity
            if temp is not None and hum is not None:
                self.temperature = temp
                self.humidity = hum
                return True
            else:
                print("[WARNING] Sensor reading returned None for temperature or humidity.")
                return False
        except RuntimeError as e:
            print(f"[WARNING] RuntimeError reading DHT22 sensor: {e}")
            return False
        except Exception as e:
            print(f"[ERROR] Unexpected error reading DHT22 sensor: {e}")
            return False
        
    def get_object_telemetry(self):
        if self.temperature is None or self.humidity is None:
            return None
        return {
            "temperature": round(self.temperature, 2),
            "humidity": round(self.humidity, 2)
        }


    def get_json_telemetry(self):
        if self.temperature is None or self.humidity is None:
            return None
        return json.dumps({
            "temperature": round(self.temperature, 2),
            "humidity": round(self.humidity, 2)
        })


class HttpClient:
    def __init__(self, api):
        self.api = api

    def send_post_request(self, content):
        try:
            response = requests.post(self.api, json=content, timeout=5)
            response.raise_for_status()
            print(f"[SUCCESS] POST successful to {self.api}: {response.status_code}")
            print(f"[RESPONSE] {response.text}")

            try:
                return response.json()
            except ValueError:
                print("[ERROR] Response is not valid JSON.")
                return None

        except requests.exceptions.Timeout:
            print(f"[TIMEOUT] POST request to {self.api} timed out.")
            return None
        except requests.exceptions.RequestException as e:
            print(f"[ERROR] POST request to {self.api} failed: {e}")
            return None


class IMessageHandler:
    def __init__(self, mqtt_client):
        self.mqtt_client = mqtt_client
        self.client_active = False
        self.last_active_time = 0
        self.active_timeout = 5
        self.mqtt_client.message_handler = self.on_message

    def on_message(self, client, userdata, msg):
        try:
            topic = msg.topic
            payload = msg.payload.decode('utf-8')
            print(f"[RECEIVED] Message on topic '{topic}': {payload}")

            if topic == REQUEST_LIVE_TELEMETRY_TOPIC:
                data = json.loads(payload)
                if isinstance(data, dict):
                    if data.get("client_active") is True:
                        print("[CONNECTED] 'client_active' is True. Starting publication.")
                        self.client_active = True
                        self.last_active_time = time.time()
                    elif data.get("client_active") is False:
                        print("[DISCONNECTED] 'client_active' is False. Stopping publication.")
                        self.client_active = False
                    else:
                        print("[WARNING] 'client_active' is neither True nor False, or is missing.")
                else:
                    print("[WARNING] JSON content is not a dictionary object.")

        except json.JSONDecodeError:
            print("[ERROR] The message is not valid JSON.")
        except Exception as e:
            print(f"[ERROR] Failed to process message: {e}")


    def handle_publication(self):
        current_time = time.time()
        if self.client_active and (current_time - self.last_active_time) > self.active_timeout:
            print("[WARNING] Timeout expired. Disabling publication.")
            self.client_active = False

        if self.client_active:
            telemetry_json = self.mqtt_client.dht22_sensor.get_json_telemetry()
            if telemetry_json:
                self.mqtt_client.publish("mqtt/telemetry", telemetry_json)
                print("[SUCCESS] Telemetry published.")

class MqttClient:
    def __init__(self, broker_ip, dht22_sensor, broker_port=1883, topics_to_subscribe=None):
        self.broker_ip = broker_ip
        self.broker_port = broker_port
        self.topics_to_subscribe = topics_to_subscribe if topics_to_subscribe else []
        self.client = mqtt.Client()
        self.dht22_sensor = dht22_sensor
        self.client.on_message = self.on_message
        self.client.on_disconnect = self.on_disconnect
        self.message_handler = None
    def connect(self):
        try:
            self.client.connect(self.broker_ip, self.broker_port)
            print(f"[CONNECTED] Connected to MQTT Broker at {self.broker_ip}:{self.broker_port}")

            for topic in self.topics_to_subscribe:
                self.client.subscribe(topic)
                print(f"[SUBSCRIBED] Subscribed to topic: {topic}")

            return True

        except Exception as e:
            print(f"[ERROR] Failed to connect to MQTT broker: {e}")
            print("[ERROR] Ensure the broker is running and the IP/port are correct.")
            return False
    
    def on_disconnect(self, client, userdata, rc):
        print(f"[WARNING] Disconnected from MQTT broker with code {rc}")
        if rc != 0:
            print("[INFO] Attempting to reconnect...")
            while True:
                try:
                    client.reconnect()
                    print("[SUCCESS] Successfully reconnected to MQTT broker")
                    for topic in self.topics_to_subscribe:
                        client.subscribe(topic)
                        print(f"[SUBSCRIBED] Re-subscribed to topic: {topic}")
                    break
                except Exception as e:
                    print(f"[ERROR] Reconnect failed: {e}, retrying in 3 seconds...")
                    time.sleep(3)

    def publish(self, topic, message):
        result = self.client.publish(topic, message)
        if result.rc == 0:
            print(f"[SUCCESS] Published to {topic}: {message}")

        else:
            print(f"[ERROR] Failed to publish to {topic}, code: {result.rc}")


    def on_message(self, client, userdata, msg):
        if self.message_handler:
            self.message_handler(client, userdata, msg)
        else:
            print("[WARNING] No message_handler defined to process messages")

    def loop_start(self):
        self.client.loop_start()

    def loop_stop(self):
        self.client.loop_stop()


# class SMTPEmailSender:
#     def __init__(self, server, port, username, password, sender_email):
#         self.server = server
#         self.port = port
#         self.username = username
#         self.password = password
#         self.sender_email = sender_email

#     def send_email(self, recipient_emails, subject, body):
#         if isinstance(recipient_emails, str):
#             recipient_emails = [recipient_emails]

#         msg = EmailMessage()
#         msg['From'] = self.sender_email
#         msg['To'] = ", ".join(recipient_emails)
#         msg['Subject'] = subject
#         msg.set_content(body)

#         try:
#             with smtplib.SMTP(self.server, self.port) as smtp:
#                 smtp.starttls()  # Remove if TLS not used
#                 smtp.login(self.username, self.password)
#                 smtp.send_message(msg)
#             print(f"Email sent successfully to: {', '.join(recipient_emails)}")
#         except Exception as e:
#             print(f"Error sending email: {e}")


def main():
    dht22_sensor = DHT22Sensor()
    my_http_client = HttpClient(f"http://{pi_url}/api/sensor-data")
    my_mqtt_client = MqttClient(pi_url, dht22_sensor, topics_to_subscribe=["mqtt/request/liveTelemetry"])
    my_mqtt_handler = IMessageHandler(my_mqtt_client)

    while not my_mqtt_client.connect():
        print("[ERROR] Failed to connect to MQTT broker. Retrying in 3 seconds...")
        time.sleep(3)

    my_mqtt_client.loop_start()

    last_http_time = 0

    try:
        while True:
            try:
                if dht22_sensor.read_telemetry():
                    my_mqtt_handler.handle_publication()

                    current_time = time.time()
                    if current_time - last_http_time >= interval:
                        data = dht22_sensor.get_object_telemetry()
                        if data:
                            my_http_client.send_post_request(data)
                        last_http_time = current_time

            except Exception as e:
                print(f"[ERROR] Main loop error: {e}")

            time.sleep(1.5)
    except KeyboardInterrupt:
        print("\n[INFO] Interrupted by user. Closing connection...")
    finally:
        my_mqtt_client.loop_stop()



if __name__ == "__main__":
    main()