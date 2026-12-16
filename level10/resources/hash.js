import * as std from "std";

const line = std.in.getline(); 
let h = 0x811c9dc5;               
for (let i = 0; i < line.length; i++) {
    h ^= line.charCodeAt(i);
    h = Math.imul(h, 0x01000193) >>> 0;
}
std.out.puts((h >>> 0).toString(16).padStart(8, "0") + "\n");