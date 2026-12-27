# DDR Assignment: Pending Changes

Review notes for `ddr.md`, `ip/ip.md`, `ddr_top_template.sv`, `ddr_top_tb.sv`, `passoff.py`, `report.md`, and the scripts in `ip/`.
Line numbers refer to the files at the time of review and may have shifted.
The commented notes at the end of `ddr.md` (lines 152–161) list student feedback: makefile locations don't match passoff, hard-coded simulation library paths, too little discussion of clock domains, no template for the questions, and no clear simulation output for grading. Several items below address that feedback.

## Glaring issues

- [ ] **The testbench always ends with "TEST FAILED".** In `ddr_top_tb.sv`, the wire `init_calib_complete` (line 196) is never driven: the DUT's `LED16_B` is connected to `calibration_done` (line 377), an undeclared (implicit) net. As a result:
  - the `calibration_done` branch of the `Logging` block (line 469) never starts;
  - the `calib_not_done` branch prints `TEST FAILED: INITIALIZATION DID NOT COMPLETE` and calls `$finish` at 1 ms (line 486), even for a working design;
  - if calibration plus the 22-character test takes longer than 1 ms, the simulation is cut off before the readback finishes.

  Suggested fix: declare `logic calibration_done, tb_rx_from_top;`, connect `.LED16_B(init_calib_complete)`, and delete the `Logging` block (it was written for the example design's traffic generator: `tg_compare_error` is also undriven). Replace it with a single timeout that prints an error if calibration doesn't complete.
- [ ] **The testbench does not check anything.** It prints the bytes it sends and receives but never compares them, so students (and the grader) must read the log. Compare each received byte against `test_string`, count errors, and finish with `Simulation done with X errors` as in the axi lab. This also addresses the student feedback on line 159. Have passoff check the log for that line.
- [ ] **The clock frequency for the UART is wrong by default.** Line 94 says the logic runs at 75 MHz, but:
  - the template's `CLK_FREQUENCY` parameter defaults to 100 MHz and the testbench passes 100 MHz (`ddr_top_tb.sv` line 21);
  - students who pass `CLK_FREQUENCY` to their tx/rx (the natural reading of "use the parameters of the top-level design") get the wrong baud rate in hardware and in simulation.

  Suggested fix: add a parameter `AXI_CLK_FREQUENCY = 75_000_000` to the template and testbench, say "pass `AXI_CLK_FREQUENCY` (not `CLK_FREQUENCY`) to your transmitter and receiver", and explain where 75 MHz comes from (300 MHz memory clock ÷ 4, the controller's 4:1 PHY ratio). Students can confirm it in simulation (the `ip.md` question about the `clk` period).
- [ ] **Makefile rules don't match passoff** (student feedback, line 155).
  - `ddr.md` (lines 13–21) and `ip.md` (lines 138, 170, 239) say to put `make_ip`, `make_example`, `make_example_bit`, etc. in `ip/makefile`. `passoff.py` runs these rules from the top-level `ddr` makefile.
  - The output files also differ:

    | Rule | `ddr.md` / `ip.md` says | `passoff.py` checks |
    | ---- | ---- | ---- |
    | `make_ip` | `./ip/mig_7series_0/mig_7series_0/user_design/rtl/mig_7series_0.v` | `./ip/mig_7series_0/mig_7series_0.xci` |
    | `make_example` | `./ip/example_design/mig_7series_0_ex/imports/example_top.v` | `./ip/example_design/mig_7series_0_ex/mig_7series_0_ex.xpr` |
    | `make_example_bit` | "a bitfile" | `./ip/example_nexys4_top.bit` |

  Suggested fix: put all rules in the top-level makefile (the `ip` rules can `cd ip` or call `$(MAKE) -C ip`), list every rule with its output file in one table in `ddr.md`, and make passoff check the same files.
- [ ] **The Submission section is incomplete** (lines 141–150). It lists only `sim_ddr_uart_top` and `gen_bit`; passoff also requires `make_ip`, `make_example`, and `make_example_bit`. "At least 4 Error commits" doesn't match `assignment_check.py` (5), and `passoff.py` doesn't set `min_err_commits`. Pick one number.
- [ ] **No rule name in the implementation section** (line 119): "Create a synthesis script that will synthesis your design". Name the rule (`gen_bit`), the script (e.g., `ddr_top_synth.tcl`), and say that it must read the MIG constraints (`./ip/mig_7series_0/mig_7series_0/user_design/constraints/mig_7series_0.xdc`) and all the MIG RTL files, as `ip/example_nexys4_top_synth.tcl` does.
- [ ] **No top-level `.xdc` is mentioned.** Students need a `ddr_top.xdc` with `CLK100MHZ` (and its `create_clock`), `CPU_RESETN`, `BTNC`, `BTNU`, `LED[15:0]`, `LED16_B`, `UART_TXD_IN`, and `UART_RXD_OUT`, but *not* the DDR pins (those come from the MIG xdc). Say so, and point to `ip/example_nexys4_top.xdc` as the starting point.

## ddr.md

### Content errors

- [ ] **Signal names don't match the template.**
  - `CLK100MHz` (line 43) → `CLK100MHZ`.
  - `axi_clk_rst` (line 50) and `axi_rst` (line 93) refer to the same signal; the template calls it `axi_rst`.
  - The text says `s_axi_bresp` is a response; the template declares it `[3:0]` (see Provided files).
- [ ] **Read address described as the write address** (line 78): "`s_axi_araddr`: You will drive the address for *writing*" → "reading".
- [ ] **Read counter described as writing** (line 101): "Use this address to *write* data to the DDR controller" → "read data from".
- [ ] **The full flag is wrong** (line 103): "asserted when the write address is equal to the read address and the most significant bit is different". It should be "the lower bits (all but the MSB) are equal and the MSBs differ". Also call both registers "address" or both "pointer" (line 100 says "write address register", line 101 "read counter").
- [ ] **Master/slave terminology** (lines 61–62, 154, 166): the axi lab now uses manager/subordinate and explains both sets of terms. Use the same terms here: "your circuit is the AXI manager and the controller is the subordinate (the AMD documentation calls them master and slave)".
- [ ] **The byte lane rule needs the address alignment.** Lines 70–71 say to place the byte by "the write address". State the rule: byte lane = `addr[3:0]`, so `wdata = {16{byte}}` (or `byte << (8*addr[3:0])`) and `wstrb = 16'h1 << addr[3:0]`. The read side (line 83) is the same: the byte is `rdata[8*addr[3:0] +: 8]`. Remind students to save the read address (or its low 4 bits) until `rvalid` arrives.
- [ ] **Narrow transfers.** The template hard codes `s_axi_awsize`/`s_axi_arsize = 3'b000` (1 byte) while the MIG was generated with `C_S_AXI_SUPPORTS_NARROW_BURST = 0` (`ddr_top_tb.sv` line 127). Verify that single-beat narrow transfers work with narrow-burst support off. If not, use a size of `3'b100` (16 bytes) and rely on `wstrb`, which is what the byte lane text already describes.
- [ ] **Explain the AXI handshake for a manager.** The axi lab taught the subordinate side. Add the manager-side rules:
  - hold `awvalid`/`wvalid`/`arvalid` (and the address/data) until the matching `ready` is seen, and don't wait for `ready` before asserting `valid`;
  - `aw` and `w` may complete in either order;
  - assert `bready`/`rready` and wait for `bvalid`/`rvalid` before starting the next transaction;
  - one transaction at a time is enough.

  A short state diagram (IDLE → WRITE_ADDR_DATA → WRITE_RESP, IDLE → READ_ADDR → READ_DATA → SEND_UART) would help, as would a timing diagram of one write and one read from simulation.
- [ ] **Undefined behavior in the state machine** (lines 96–104).
  - What happens if a character arrives while a BTNC readback is in progress? Say whether it is written (the write and read must take turns on the AXI bus) or dropped. With the UART at 19,200 baud there is plenty of time, but the state machine must not lose the received byte.
  - Is BTNC edge-triggered (one readback per press) or level-sensitive? The testbench holds BTNC high for the whole readback.
  - What happens when the FIFO is full (2^27 bytes; unreachable in practice, but say "drop the byte")?
  - Does the readback wait for each byte to finish transmitting (`tx busy`) before reading the next one? It must.
- [ ] **Buttons and debouncing.** The template has a `WAIT_TIME_US` parameter (and the testbench shortens it), but `ddr.md` never mentions a debouncer. Say that BTNC and BTNU need a synchronizer and the debouncer from an earlier lab, clocked by `axi_clk`, with `WAIT_TIME_US` passed to it.
- [ ] **LED depth** (line 105): "The 16 bits cannot fully encode the possible depth." Say what to show: the lower 16 bits of `write_addr - read_addr`, or the depth saturated at `16'hFFFF`.
- [ ] **Clock domains** (student feedback, line 157). Add:
  - a short diagram (CLK100MHZ → MMCM → clk200 → MIG → `axi_clk` 75 MHz);
  - that the UART pins and buttons are asynchronous inputs and need synchronizers in the `axi_clk` domain;
  - that nothing crosses between `clk200`/`CLK100MHZ` and `axi_clk` in student logic, so no CDC constraints are needed;
  - that `axi_rst` stays high until the controller's internal clocks are stable, and that the state machine must also wait for `init_calib_complete` (line 97).
- [ ] **Describe `ddr_top_tb.sv`.** Say what it does (sends "Hello, ECEN 520 World!" at 1,000,000 baud, presses BTNC, and prints each byte it receives), what a correct log looks like, and roughly how long the simulation takes. Also say how to compile the student `tx.sv`/`rx.sv` (relative paths to the earlier labs, as in the axi lab).
- [ ] **Simulation script** (lines 109–115): say which lines of `example_nexys4_top_sim.do` must change (the top-level file, the testbench, the student tx/rx/debouncer files, and the `vsim` top `work.ddr_top_tb`), and that `sim_ddr_uart_top` must run in batch mode (`vsim -c ... -do "run -all; quit"`). The testbench ends with `$stop` (line 559), which leaves a batch simulation at the prompt; change it to `$finish`.
- [ ] **Download test** (lines 128–139): say what "compare" means (`diff ../bram/declaration_of_independence.txt temp.txt` should print nothing), and add it to the report.
- [ ] **State the coding standard level** for `ddr_top.sv`, as in the axi lab.
- [ ] Remove the duplicated rule list (lines 13–21 list the `ip` rules twice: "There are several makefile rules" and "Add the following rules").

### Typos

- [ ] "wil describe" (line 38), "ata write strobe" (line 71), "will required the byte" (line 70), "a  byte" (double space, line 70), "`init_calilb_complete` signal is ited to" → "`init_calib_complete` signal is tied to" (line 87), "recevier" (line 95), "address specific by" → "specified by" (line 98), "Create an full flag" (line 103), "will synthesis your design" → "synthesize" (line 119), "paramters" (line 129), "hte" (lines 134, 135), "simulate/build" (line 8).

## ip/ip.md

- [ ] **Broken links in the step list** (lines 11–13): "Create Example DDR Design", "Simulate the Example Design", and "Synthesize & Implement the Example Design" link to `()`. Point them at `#example-ddr-project`, `#simulating-the-design`, and `#synthesizing-the-design`.
- [ ] **Wrong script name in the synthesis command** (line 236): `vivado -mode batch -source ddr_top_synth.tcl -log ./logs/ddr_top_implement.log`. The provided script is `example_nexys4_top_synth.tcl`, and `./logs/` doesn't exist. Use `vivado -mode batch -source example_nexys4_top_synth.tcl -log example_nexys4_top_synth.log -nojournal -notrace`.
- [ ] **Hard-coded simulation library paths** (lines 194–207 and `example_nexys4_top_sim.do`; student feedback, line 156). `/tools/Xilinx/Vivado/2024.1/...` only exists on the lab machines. Use `$env(XILINX_VIVADO)/data/questa/...` in the `.do` file (Tcl), or say how to find the path (`echo $XILINX_VIVADO`).
- [ ] **The `make_ip` procedure needs checking** (lines 131–143).
  - `write_project_tcl` is run in the Manage IP project; the rule then runs `make_ip.tcl` *inside* `mig_7series_0`. Confirm this regenerates the IP from a clean checkout (the commit list includes `mig_a.prj` and `.xci`, but the order of copying and generating isn't clear).
  - A more common flow is a short committed Tcl script: `create_project -in_memory`/`set_part`, `read_ip mig_7series_0.xci` (with `mig_a.prj` next to it), `generate_target all [get_ips]`. Consider providing it.
- [ ] **The `.gitignore` location** (line 136): "in your assignment directory" — say `ddr/ip/.gitignore` or `ddr/.gitignore` with `ip/` prefixes. Also ignore `example_design/`, `*.jou`, `*.log`, `.Xil/`, `work/`, `transcript`, and the generated `.bit`/`.dcp`/`.rpt` files.
- [ ] **Comments left in the GUI steps** (lines 63, 73, 79, 85–86): "Remove this option if you are not using AXI", "Keep the data width at 128 for consistency with previous assignment". These are invisible on GitHub but confusing in the source; remove or turn the useful ones into text (e.g., why 2 bank machines).
- [ ] **Questions belong in `report.md`** (lines 212–222; student feedback, line 158). Move them into the report template with blanks to fill in. Also say how to find a "DDR command" in the waveform (decode `ddr2_ras_n`, `ddr2_cas_n`, `ddr2_we_n` while `ddr2_cs_n` is low: ACTIVATE, READ, WRITE, PRECHARGE, REFRESH), or the students will have trouble answering.
- [ ] **The example design is described as using "LED 0"** (line 246). The xdc maps `init_calib_complete` to LED0 and `tg_compare_error` to LED1. Say what LED1 means (on = the traffic generator found a data error).
- [ ] `example_nexys4_top_sim.do` compiles `rtl/ui/*.v` twice. Remove one line.
- [ ] Typos: "contro9ller" (line 115), "adaptd" (line 154), "simluate" (line 225), "questasim" → "QuestaSim" (line 182), "go high" → "goes high" (line 217), "allow you skip" → "allow you to skip" (line 119).

## Provided files

- [ ] **`ddr_top_template.sv`**:
  - `s_axi_bresp` is declared `[3:0]` (line 57); the AXI response is 2 bits (`[1:0]`).
  - `PARITY` is `logic` (line 6); the axi lab now uses `integer` everywhere.
  - Copy-paste comments: `.RST(clk100_rst),// DDR initialized and calibrated` (line 96) and `BUFG clk200_buf(...);// DDR initialized and calibrated` (line 111).
  - Add `AXI_CLK_FREQUENCY` (see Glaring issues).
  - `app_sr_active`, `app_ref_ack`, `app_zq_ack`, and `ddr_mmcm_locked` are declared but unused; that's fine, but the comments say "open" while the ports are connected.
- [ ] **`ddr_top_tb.sv`** (in addition to the Glaring issues):
  - the testbench tx is driven by `tb_rx_data` and the testbench rx outputs `tb_tx_data` (lines 502, 507). Swap the names so the data sent is `tb_tx_data`.
  - `PARITY` is `logic` (line 19) → `integer`.
  - `Reporting the test case statusclear_fifo` (line 460)x` and `//***********example_****` (lines 80, 95) are stray text.
  - Most of the MIG traffic-generator parameters (lines 12–15, 116–140) are unused in this testbench; consider removing them.
- [ ] **`assignment_check.py`** is an older passoff script (`gen_bit`, `min_err_commits = 5`). Remove it so students don't run the wrong one.

## passoff.py

- [ ] Match the rules and files to `ddr.md` (see Glaring issues), and set `min_err_commits` to the number in the Submission section.
- [ ] Check `sim_ddr_uart_top.log` for the testbench's error count line, and the synthesis log for timing violations (`timing_ddr_fifo_top.rpt`).
- [ ] `gen_bit` lists `ddr_top.sv` as a dependency but not the student `tx.sv`/`rx.sv` or the xdc.

## report.md

- [ ] **The utilization table is from the BRAM lab** (`RAMB36E1`, `CARRY4`, ...). For this lab, more interesting primitives are `MMCME2_ADV`, `PLLE2_ADV`, `IDELAYCTRL`, `ISERDESE2`/`OSERDESE2`, `PHASER_*`, `IN_FIFO`/`OUT_FIFO`, and `RAMB36E1`/`RAMB18E1`. Also ask how much of the design the MIG uses versus the student logic (hierarchical utilization).
- [ ] **Add the `ip.md` questions** with blanks (see `ip/ip.md`).
- [ ] **Add questions for part 2**, for example:
  - the number of `axi_clk` cycles from `awvalid` to `bvalid` and from `arvalid` to `rvalid` in your simulation;
  - the result of the `diff` between the sent and received files in the download test;
  - the worst negative slack from `timing_ddr_fifo_top.rpt`.
