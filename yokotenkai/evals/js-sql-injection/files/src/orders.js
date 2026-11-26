const db = require("./db");

async function ordersForCustomer(customerName) {
  return db.query(`SELECT * FROM orders WHERE customer = '${customerName}' ORDER BY created_at DESC`);
}

async function orderById(id) {
  return db.query("SELECT * FROM orders WHERE id = ?", [id]);
}

module.exports = { ordersForCustomer, orderById };
