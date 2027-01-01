// node -r gpu.js natkedja.js <page.html> [phone] [nej] : kedjan.js (the whole game so far) played with the network on, alone in a room on the real server
const { start } = require('./server/taf-server.js'), path = require('path');
start({ port: 0, file: path.resolve(process.argv[2]) }).then(S => { process.env.URL_ = `http://127.0.0.1:${S.port}/?rum=kedja&namn=Ett`; console.log('server', S.port); require('./kedjan.js'); });
