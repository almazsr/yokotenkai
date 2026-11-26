// Thin wrapper over the driver. query(sql, params?) -> Promise<rows>
const driver = require("./driver");
module.exports = { query: (sql, params = []) => driver.run(sql, params) };
