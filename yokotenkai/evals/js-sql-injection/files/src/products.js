const db = require("./db");

async function searchProducts(term) {
  return db.query("SELECT * FROM products WHERE title LIKE ?", [`%${term}%`]);
}

module.exports = { searchProducts };
