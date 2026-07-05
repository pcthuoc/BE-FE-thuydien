/**
 * config.js — Load configuration from .env
 */
require('dotenv').config();

module.exports = {
  station: {
    host: process.env.WS_STATION_HOST || '0.0.0.0',
    port: parseInt(process.env.WS_STATION_PORT, 10) || 9000,
  },
  browser: {
    host: process.env.WS_BROWSER_HOST || '0.0.0.0',
    port: parseInt(process.env.WS_BROWSER_PORT, 10) || 9001,
  },
  dbPath: process.env.DB_PATH || '../db.sqlite3',
  stationAuthKey: process.env.STATION_AUTH_KEY || '',
  lateThresholdSec: parseInt(process.env.LATE_THRESHOLD_SEC, 10) || 300,
  maxQueue: parseInt(process.env.MAX_QUEUE, 10) || 200,
};
