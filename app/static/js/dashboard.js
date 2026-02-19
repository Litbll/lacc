const telemetryFeed = document.getElementById('telemetry-feed');
const orderFeed = document.getElementById('order-feed');
const metricDrones = document.getElementById('metric-drones');
const metricOrders = document.getElementById('metric-orders');
const metricEta = document.getElementById('metric-eta');

function addFeedItem(container, text) {
  const item = document.createElement('li');
  item.textContent = text;
  container.prepend(item);
  while (container.children.length > 6) {
    container.removeChild(container.lastChild);
  }
}

async function refreshMetrics() {
  try {
    const dronesResp = await fetch('/api/v1/drones');
    const dronesJson = await dronesResp.json();
    const drones = dronesJson.data || [];
    const active = drones.filter((d) => d.status !== 'idle').length;
    metricDrones.textContent = `${active}/${drones.length}`;

    const ordersResp = await fetch('/api/v1/orders?status=dispatched');
    const ordersJson = await ordersResp.json();
    const inFlight = ordersJson.data || [];
    metricOrders.textContent = `${inFlight.length}`;
    metricEta.textContent = inFlight.length ? '45' : '--';
  } catch (err) {
    console.error(err);
  }
}

function connectDroneStream() {
  const protocol = window.location.protocol === 'https:' ? 'wss' : 'ws';
  const socket = new WebSocket(`${protocol}://${window.location.host}/ws/drones`);

  socket.onmessage = (event) => {
    const message = JSON.parse(event.data);
    if (message.type === 'telemetry') {
      const payload = message.payload;
      addFeedItem(
        telemetryFeed,
        `Drone ${message.drone_id} | ${payload.lat.toFixed(4)}, ${payload.lng.toFixed(4)} | ${payload.temperature_c}C`
      );
    }
  };

  socket.onclose = () => {
    setTimeout(connectDroneStream, 2000);
  };
}

function connectOrderStream() {
  const protocol = window.location.protocol === 'https:' ? 'wss' : 'ws';
  const socket = new WebSocket(`${protocol}://${window.location.host}/ws/orders`);

  socket.onmessage = (event) => {
    const message = JSON.parse(event.data);
    if (message.type === 'order_event') {
      addFeedItem(orderFeed, message.summary);
    }
  };

  socket.onclose = () => {
    setTimeout(connectOrderStream, 2000);
  };
}

refreshMetrics();
setInterval(refreshMetrics, 10000);
connectDroneStream();
connectOrderStream();
