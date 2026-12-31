// SPDX-License-Identifier: GPL-2.0-only
// Set NX_GHIDRA_OUTPUT to an absolute output path and NX_GHIDRA_PROBE_SIZE
// to the ELF symbol size. NX_GHIDRA_SYMBOL defaults to syna_dev_probe.
// Run with a Ghidra project opened without autoanalysis.
import ghidra.app.script.GhidraScript;
import ghidra.app.decompiler.*;
import ghidra.program.model.symbol.Symbol;
import ghidra.program.model.listing.*;
import ghidra.program.model.address.Address;
import ghidra.program.model.address.AddressSet;
import ghidra.app.cmd.disassemble.DisassembleCommand;
import java.io.*;
public class InspectProbe extends GhidraScript {
 public void run() throws Exception {
  String symbol = System.getenv().getOrDefault("NX_GHIDRA_SYMBOL", "syna_dev_probe");
  java.util.List<Symbol> symbols = currentProgram.getSymbolTable().getGlobalSymbols(symbol);
  if (symbols.size() != 1) throw new Exception("Expected one symbol, found " + symbols.size());
  Address addr = symbols.get(0).getAddress();
  long size = Long.parseLong(System.getenv("NX_GHIDRA_PROBE_SIZE"));
  Address end = addr.add(size - 1);
  AddressSet body = new AddressSet(addr, end);
  DisassembleCommand dis = new DisassembleCommand(addr, body, true);
  dis.applyTo(currentProgram, monitor);
  Function f = getFunctionAt(addr);
  if (f == null) f = createFunction(addr, symbol);
  if (f == null) throw new Exception("No function at " + addr);
  f.setBody(body);
  DecompInterface dec = new DecompInterface();
  dec.openProgram(currentProgram);
  DecompileResults result = dec.decompileFunction(f, 120, monitor);
  try (PrintWriter out = new PrintWriter(new File(System.getenv("NX_GHIDRA_OUTPUT")))) {
   out.println("Address: " + addr + " Body: " + f.getBody());
   if (result.decompileCompleted()) out.println(result.getDecompiledFunction().getC());
   else out.println("Decompile error: " + result.getErrorMessage());
   InstructionIterator it = currentProgram.getListing().getInstructions(f.getBody(), true);
   while (it.hasNext()) { Instruction ins = it.next(); out.println(ins.getAddress() + " " + ins); }
  }
  dec.dispose();
 }
}
