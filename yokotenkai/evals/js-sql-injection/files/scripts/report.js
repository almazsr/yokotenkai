// Ad-hoc report: node scripts/report.js <region>
const db = require("../src/db");
const region = process.argv[2];
db.query("SELECT count(*) FROM orders WHERE region = '" + region + "'").then(console.log);
