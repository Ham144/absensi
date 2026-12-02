export function jakartaDate(d = new Date()): string {
  return d.toLocaleDateString("en-CA", { timeZone: "Asia/Jakarta" });
}
