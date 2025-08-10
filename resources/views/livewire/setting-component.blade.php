@section('title', 'Settings | IoT Platform')

<div class="settings">

    <section class="settings__element settings__element--type-config" aria-label="Configuration Settings">

        <form id="connect-to-broker" class="settings__form" method="POST" aria-labelledby="status-title">
            @csrf
            <h2 id="connect-title" class="settings__form-title">Connect to Mqtt Broker</h2>
            <p>
                <label for="status-button">Check if the Mqtt Broker is active.</label>
            </p>
            <div class="settings__form-group--submit-form">
                <button id="connect-to-broker-button" class="settings__submit-button settings__submit-button--connect-to-broker-button" type="submit" aria-live="polite">Connect to broker</button>
            </div>
        </form>

        <form id="mqtt-form" class="settings__form settings__form--mqtt-communication" aria-labelledby="mqtt-title">
            @csrf
            <h2 id="mqtt-title" class="settings__form-title">MQTT Communication</h2>

            <div class="settings__form-group">
                <label for="mqtt-ip">IP Address:</label>
                <input class="settings__form-input" type="text" name="mqtt_ip" id="mqtt-ip" aria-required="true" aria-describedby="mqtt-ip-error">
            </div>

            <div class="settings__form-group">
                <label for="mqtt-port">Port:</label>
                <input class="settings__form-input" type="number" name="mqtt_port" id="mqtt-port" min="1" aria-required="true" aria-describedby="mqtt-port-error">
            </div>

            <div class="settings__form-group--submit-form">
                <button class="settings__submit-button settings__submit-button--store-button" type="submit">Save</button>
            </div>
        </form>

        <form id="thresholds-settings-form" class="settings__form settings__form--thresholds" aria-labelledby="thresholds-title">
            @csrf
            <h2 id="thresholds-title" class="settings__form-title">Thresholds</h2>

            <div class="settings__form-group">
                <label for="temp_min">Minimum Temperature (°C):</label>
                <input
                    class="settings__form-input"
                    type="number"
                    name="temp_min"
                    id="temp_min"
                    step="0.1"
                    min="-50"
                    max="150"
                    aria-required="true"
                    aria-describedby="temp_min_error"
                >
            </div>

            <div class="settings__form-group">
                <label for="temp_max">Maximum Temperature (°C):</label>
                <input
                    class="settings__form-input"
                    type="number"
                    name="temp_max"
                    id="temp_max"
                    step="0.1"
                    min="-50"
                    max="150"
                    aria-required="true"
                    aria-describedby="temp_max_error"
                >
            </div>

            <div class="settings__form-group">
                <label for="humidity_min">Minimum Humidity (%):</label>
                <input
                    class="settings__form-input"
                    type="number"
                    name="humidity_min"
                    id="humidity_min"
                    step="1"
                    min="0"
                    max="100"
                    aria-required="true"
                    aria-describedby="humidity_min_error"
                >
            </div>

            <div class="settings__form-group">
                <label for="humidity_max">Maximum Humidity (%):</label>
                <input
                    class="settings__form-input"
                    type="number"
                    name="humidity_max"
                    id="humidity_max"
                    step="1"
                    min="0"
                    max="100"
                    aria-required="true"
                    aria-describedby="humidity_max_error"
                >
            </div>

            <div class="settings__form-group--submit-form">
                <button class="settings__submit-button settings__submit-button--store-button" type="submit">
                    Save
                </button>
            </div>
        </form>

    </section>

</div>
<dialog id="alert-modal" class="dashboard__modal" role="alertdialog" aria-labelledby="modal-alert" aria-describedby="modal-description ">
    <div class="dashboard__modal-icon-container">
        <i id="icon-modal" class="dashboard__modal-icon"></i>
    </div>

    <div class="dashboard__modal-paragraph-container">
        <p id="paragraph-modal" class="dashboard__paragraph"></p>
    </div>

    <div class="dashboard__modal-button-container">
        <button id="button-modal" class="dashboard__modal-button" aria-label="Close modal">✖</button>
    </div>
</dialog>
<script>
    window.mqttConfig = @json($mqttConfig);
    window.thresholdsConfig = @json($thresholdsConfig);
</script>