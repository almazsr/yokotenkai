const db = require("./db");

async function findUserByEmail(email) {
  const rows = await db.query(`SELECT * FROM users WHERE email = '${email}'`);
  return rows[0] || null;
}

async function deleteUser(id) {
  return db.query("DELETE FROM users WHERE id = " + id);
}

async function listActiveUsers() {
  return db.query("SELECT * FROM users WHERE active = 1");
}

module.exports = { findUserByEmail, deleteUser, listActiveUsers };
