# MicroBlaze Assignment: Pending Changes

Review notes for `microblaze.md`, `demo_io.md`, `mb_uart.md`, `passoff.py`, `report.md`, and the provided files (`demo_io.c`, `demo_io_vitis.py`, `mb_uart.c`, `seven_segment8_wrapper.v`).
Line numbers refer to the files at the time of review and may have shifted.
The commented notes at the end of `microblaze.md` (lines 31–39) list open items and student feedback: no good way to grade, no resource utilization in the report, a thin report, no debugging guidance, a missing list of deliverables, and common Vivado errors (the xdc/top-level problem and the `gpio_LED_tri_o` port naming). Several items below address that feedback.

## Glaring issues

- [x] **`seven_segment8_wrapper.v` does not match the students' `seven_segment8` module.** The rx_sim spec (`rx_sim/UART_Receiver_sim.md` lines 137–146) defines `blank` as 8 bits and separate `CA`…`CG`, `DP` outputs. The wrapper connects a 1-bit `blank` (`control[8]`) and a `segment` port that doesn't exist, so the block design won't elaborate. Suggested fix: *Resolved:* the wrapper now has a 16-bit `control` (`dp_in` = [7:0], `blank` = [15:8]) and builds `segment` from the individual outputs as `{DP, CA, …, CG}`, which matches the `C[7:0]` mapping in `mb_uart.md`. `mb_uart.md` line 38 now sets the second GPIO channel to 16 bits.
  - Make `control` 16 bits: `control[7:0]` → `dp_in`, `control[15:8]` → `blank`. Change the second GPIO channel in `mb_uart.md` (line 38) from 9 to 16 bits.
  - Connect the individual cathode outputs and build `segment` in the wrapper: `assign segment = {DP, CA, CB, CC, CD, CE, CF, CG};`. This matches the `C[7]` = DP, `C[6]` = CA, …, `C[0]` = CG mapping in `mb_uart.md` (lines 50–58).
  - The `anode` and `.rst(~rst_n)` connections are fine as they are.
- [x] **Stray headings pasted into `demo_io.md`.** "### Rebuilding Vitis Project from the command line" is glued to the end of line 84 ("validationcheck."), and "### Rebuilding Vivado Project from Tcl" is glued to line 140 (*inside* the Tcl code block, after `wait_on_run impl_1`) and to line 156. The one on line 140 breaks the build script if students copy it. Remove all three. *Resolved:* all three fragments removed; only the real headings remain (lines 126 and 202). Note: the new bullet on line 84, "Generate Output Products", covers exporting and saving the block diagram, not generating output products (that is the later "Generate IP output products" step); consider renaming it "Export and save the block diagram". *Also resolved:* renamed "Export and Save the Block Diagram" (line 85).
- [ ] **The block names must match the names `mb_uart.c` uses, but `mb_uart.md` says to "name the module appropriately".** The C code uses `XPAR_AXI_GPIO_LED_BASEADDR`, `XPAR_AXI_GPIO_SW_BASEADDR`, `XPAR_AXI_GPIO_BTN_BASEADDR`, `XPAR_AXI_GPIO_SSD_BASEADDR`, and `XPAR_UART_AXI_BASEADDR`. These come from the block instance names, so state them exactly: `axi_gpio_BTN` (line 24), `axi_gpio_SSD` (line 35), and `uart_axi` (line 61). Explain that the `XPAR_*` names in `xparameters.h` are generated from the instance names, so a different name causes a compile error in Vitis.
- [x] **The terminal settings for testing the UART are missing.** Nothing in `mb_uart.md` says how to test the system. The UART uses **odd parity** by default (`PARITY = 1`), so a terminal with the usual 8N1 settings will show errors. State the baud rate (the wrapper default is now 115,200 after the axi changes), 8 data bits, odd parity, 1 stop bit, and how to set `BAUD_RATE`/`PARITY` on the block (double-click the `uart_axi` block). *Resolved:* `mb_uart.md` now explains the block parameters (double-click `uart_axi`) and has a new "Testing Your System" section: what `mb_uart.c` does, the terminal settings (115,200, 8 data bits, odd parity, 1 stop bit, no flow control), a `screen` example, and what to check. This also covers the "Explain what `mb_uart.c` does" item.
- [x] **`mb_uart.c` line 86 uses `switches` before it is read.** `Xil_Out32(XPAR_UART_AXI_BASEADDR+4, switches & 0x3)` writes an uninitialized value to the control register. Write `0x3` to clear both FIFOs (or read the switches first). See also the control register semantics item in `axi/axi_changes.md`: with level-sensitive clear bits, this write could hold the FIFOs cleared. *Resolved:* `mb_uart.c` writes `0x3` and then `0x0`, which works with either control register semantics.
- [ ] **The bitfile path in `demo_io.md` is wrong** (line 123): `./demo_io/demo_io.runs/impl_1/demo_io.bit`. The top level is the wrapper, so the file is `demo_io_bd_wrapper.bit`.

## microblaze.md

- [ ] **Add a deliverables table** (student feedback, line 37): every file that must be committed, and every makefile rule with the file it must produce. For example:
  - committed: `demo_io.xdc`, `demo_io_bd.tcl`, `demo_io.c`, `CMakeLists.txt.demo_io`, `demo_io_vitis.py`, `mb_uart.xdc`, `mb_uart_bd.tcl`, `mb_uart.c`, `CMakeLists.txt.mb_uart`, `mb_uart_vitis.py`, `custom.c`, `CMakeLists.txt.custom`, `custom_vitis.py`, the build Tcl scripts, `makefile`, `.gitignore`;
  - rules: `build_demo_io` → `./demo_io/demo_io.xsa`, `build_demo_io_vitis` → `./demo_io/vitis/demo_io/build/demo_io.elf`, and so on.
  - Say that the full passoff takes a long time (three Vivado builds plus three Vitis builds), so students should run each rule by hand first.
- [ ] **Describe the custom application** (lines 20–24) in more detail:
  - minimum requirements (e.g., uses the UART in both directions and at least one other peripheral);
  - where `custom.c` lives, and that it is built in the `mb_uart` Vitis workspace with its own Python script;
  - ask students to describe it in the report.
- [ ] **Require a bitfile with the program loaded** (line 32, "I don't have a good way of grading this"). Two options:
  - `updatemem`, which inserts an `.elf` into the MicroBlaze local memory of a bitfile. For example: `updatemem -meminfo mb_uart.mmi -data mb_uart.elf -proc mb_uart_bd_i/microblaze_0 -bit mb_uart_bd_wrapper.bit -out mb_uart_download.bit -force` (`write_mem_info` writes the `.mmi` file after implementation).
  - Associate the elf with the MicroBlaze in the Vivado project before generating the bitstream (`add_files mb_uart.elf` and `set_property SCOPED_TO_REF mb_uart_bd` / `SCOPED_TO_CELLS microblaze_0` on it).

  Either way, add rules such as `build_mb_uart_bit` and `build_custom_bit` that produce `mb_uart_download.bit` and `custom_download.bit`. These can be programmed with the hardware manager or `openocd` like the earlier labs, which makes grading the same as the other download labs. Verify the exact `-proc` path with the 2024.1 tools.
- [ ] **State the coding standard level** for the Verilog/SystemVerilog files (as in the axi lab). C code can be exempt, or follow a short C style note.
- [ ] Heading level: "# Submission and Grading" (line 26) should be "##".
- [ ] Typos: "This demo also describe" → "describes" (line 10); "named  `./mb_uart/...`" (double space, line 24).
- [ ] **Add a debugging section** (student feedback, line 35). Common problems and how to find them:
  - xdc port names that don't match the wrapper ports (open the generated `*_bd_wrapper.v` to see the exact names, e.g. `gpio_LED_tri_o[15:0]`);
  - the block design is not set as top, or the wrapper is not added;
  - critical warnings about unconstrained ports (`NSTD-1` / `UCIO-1` DRC errors at `write_bitstream`);
  - Vitis cannot find `XPAR_*` names (instance names);
  - the program runs but nothing appears in the terminal (baud rate, parity, wrong COM port);
  - using the Vitis debugger (breakpoints, stepping) and `xsdb` (`mrd`/`mwr` to read and write registers, e.g. the UART status register directly).
- [ ] Consider moving the commented "Future" notes (lines 31–39) into this file and deleting them from the md.

## demo_io.md

### Content errors

- [x] **The introduction is wrong** (line 4): "a basic MicroBlaze system with a UART". The demo has only LED and switch GPIOs; there is no UART. *Resolved:* now "a basic MicroBlaze system with GPIO peripherals for the LEDs and switches".
- [x] **The switch constraints say "LEDs"** (line 102): "Uncomment the lines for the LEDs and rename them … (`gpio_SW_tri_i`)". *Resolved:* "LEDs" → "switches".
- [ ] **The HDL wrapper step appears twice** (lines 109–114). Keep one. "This should become the 'black' top-level design" (line 111) → "bold" (Vivado shows the top module in bold).
- [ ] **`.xsa` export options are inconsistent.** The GUI step (line 117) says to keep "pre-synthesis" selected, while the Tcl flow (line 142) uses `write_hw_platform -fixed -include_bit`. The `xsdb` instructions (line 231) load the bitfile from the platform's export directory, which exists only if the `.xsa` includes the bitstream. Tell students to export *after* generating the bitstream, with "Include bitstream" selected.
- [ ] **Platform component names are inconsistent.**
  - The GUI step names it `microblaze_io_platform` (line 162), and the result is described as `microblaze_io_platfor` (typo, line 165).
  - `demo_io_vitis.py` and the `xsdb` path (line 231) use `microblaze_io`.

  Students who follow the GUI and then the script get different paths. Use one name everywhere (`microblaze_io` matches the provided files).
- [ ] **Contradictory description of the Vitis step.**
  - Line 151 says "You will run a program template and not do any code editing", but students copy `demo_io.c` and edit `CMakeLists.txt`.
  - Line 167 says "we will modify a hello world application", but the steps use the empty application.
- [x] **Unresolved TODO** (line 108): "Review the files **TODO** to see what was generated." Either name the files (e.g., `demo_io.gen/sources_1/bd/demo_io_bd/synth/demo_io_bd.v` and the `ip/` directory) or remove the sentence. *Resolved:* replaced with descriptions of `synth/demo_io_bd.v`, `ip/`, and `hw_handoff/`.
- [x] **Clocking wizard reset** (line 54): say why this matters. The board's `CPU_RESETN` is active low, and the block automation creates an active-high reset by default. *Resolved:* line 54 now says the board reset is active low.
- [ ] **xdc port naming** (lines 93–102, student feedback line 38): explain where the names come from. The external interface `gpio_LED` of type GPIO becomes the ports `gpio_LED_tri_o[15:0]` (`_tri_o` for outputs, `_tri_i` for inputs, `_tri_t`/`_tri_io` for bidirectional). Students can confirm the names in the generated wrapper. Show one example line, e.g. `set_property -dict { PACKAGE_PIN H17 IOSTANDARD LVCMOS33 } [get_ports { gpio_LED_tri_o[0] }];`.
- [ ] **Exporting the block diagram Tcl** (line 87) is listed before "Save block diagram" (line 89). Save first, then export (the export reflects the saved design), and say that the exported Tcl must be re-exported whenever the block diagram changes.

### Build flow

- [ ] **Provide the Tcl as a file** (e.g., `demo_io_build.tcl`) rather than "execute the following commands" in an interactive session (lines 130–143). Also:
  - give the full makefile command, `vivado -mode batch -source demo_io_build.tcl -log build_demo_io.log`, and have passoff check the log;
  - run `make_wrapper` with `-force` so a rebuild works;
  - add `update_compile_order -fileset sources_1` after `add_files`.
- [ ] **`.gitignore` and clean:** list what to ignore and clean (`demo_io/`, `mb_uart/`, `.Xil/`, `*.jou`, `*.log`, `vivado*.str`, Vitis `_ide`/`.lock` files, `__pycache__`). The md says "You will need to 'ignore' these files" (line 19) without naming them. `max_repo_files = 50` in passoff will catch committed project directories, but only after a long run.
- [ ] **Vitis script** (lines 201–214):
  - `vitis -s demo_io_vitis.py` runs the script in batch mode, not "interactively" (line 211);
  - say that `demo_io.c` and `CMakeLists.txt.demo_io` must be in the assignment directory with exactly those names (the script copies them);
  - the script builds the platform right after creating it, then calls `client.get_component` again (lines 12–15); this works but the first assignment is unused;
  - running the script a second time fails because the workspace exists. Say to `rm -rf ./demo_io/vitis` first, or do it in the makefile rule.
- [ ] **Remove or update the commented "Generate bitstream with the program inserted" section** (lines 240–257). It describes the classic Vitis IDE ("bootloop", "Program Device"), which doesn't apply to Vitis 2024. If the bitfile-with-elf item above is adopted, replace it with the `updatemem` instructions.

### Typos

- [x] "re-customize IP box#" (line 72), "Sete width" (line 82), "ouptput" (line 80), "validationcheck" (line 84), "Clock 'Run Implementation'" → "Click" (line 121), "and a the" (line 145), "Entery" (line 170), "clilck … bottom pain" → "click … bottom pane" (line 181), `demo_io\vitis` → `demo_io/vitis` (line 156), "NEXYS DDR" → "Nexys 4 DDR" (line 28), "for the 2024 version of Vitis" → "2024.1". *Resolved:* all fixed ("Sete width" had already been corrected).
- [x] New typos from the latest edits: "Compoonent Location" (line 171), "filenaames" (line 210), "microblaze_io_platfor" (line 165, see the platform-name item), "located at :" (line 197), "Connect to NEXYS board" (line 231, in the xsdb comment). *Resolved:* all fixed except "microblaze_io_platfor", which is left for the platform-name item.

## mb_uart.md

- [ ] **The introduction is copied from demo_io** (lines 6–8): "This demo involves the creation of a basic MicroBlaze system with a UART… You will also learn how to recreate the Vivado project using Tcl scripts." Replace it with a summary of the system: GPIOs for LEDs, switches, buttons, and the seven-segment display, plus the custom UART.
- [ ] **Name the project, directory, and block design** (line 14): "Create a new project directory". Passoff expects `./mb_uart/mb_uart.xsa`, so specify the project `mb_uart` in `./mb_uart`. Sourcing `demo_io_bd.tcl` creates a block design named `demo_io_bd`. Tell students to rename it to `mb_uart_bd` (set `design_name` at the top of the copied Tcl) so the wrapper and paths aren't named `demo_io`.
- [ ] **Add a block diagram figure** of the finished system (MicroBlaze, AXI interconnect, four GPIOs, `uart_axi`, `seven_segment8_wrapper`, the clock and reset blocks, external ports), as was done for the axi lab.
- [ ] **Source files** (lines 17–21):
  - Reference them with relative paths (`../rx_sim/seven_segment8.sv`, `../tx_sim/tx.sv`, `../rx_sim/rx.sv`, `../axi/fifo.sv`, `../axi/uart_axi.sv`, `../axi/uart_axi_wrapper.v`) rather than copying them, as in the other labs.
  - SystemVerilog files can be added to the project; only the module that "Add Module" places on the canvas must be Verilog. That is why the wrappers exist.
- [ ] **Add Module for the UART** (line 60): "Select your uart_axi" → select `uart_axi_wrapper` (line 61 confirms this, since the default name is `uart_axi_wrapper_0`).
- [ ] **Seven-segment GPIO wiring** (lines 43–44): the port names are `gpio_io_o` and `gpio2_io_o` (line 44 says "GPI2 output"). "wrappere" (line 42), "Right clilck" (line 45), "intput" (line 43).
- [ ] **Creating the AN and C ports** (lines 45–47): "leave the type as 'Other' (you do not need to set its size)". In the Create Port dialog, the port is 1 bit unless "Create vector" is checked with a range of 7 to 0. Say to set the range explicitly.
- [ ] **Button GPIO width and bit order** (lines 25–33): note that the bit order must match the masks in `mb_uart.c` (`BTNC 0x1`, `BTNU 0x2`, `BTNL 0x4`, `BTNR 0x8`, `BTND 0x10`).
- [x] **Explain what `mb_uart.c` does** so students know what "make sure it works as you expect" (line 93) means: *Resolved:* see the terminal settings item (line 15).
  - switches → LEDs (BTND inverts, BTNL/BTNR shift, BTNU shows the UART status);
  - characters typed in the terminal are echoed back;
  - BTNC sends the switch value as a character;
  - the seven-segment display shows the RX count, TX count, UART status, and switches, one byte each.
- [ ] **Export the block diagram as `mb_uart_bd.tcl`** (line 67, "Export your block diagram file"); give the name.
- [ ] **Line 81:** "that will create the demo_io project and generate a bitstream and a the `./mb_uart/mb_uart.xsa` file" → "the mb_uart project … and the".
- [ ] **Vitis section** (lines 84–99): give the platform name, the application name (`mb_uart`), the script name (`mb_uart_vitis.py`), and the `CMakeLists.txt.mb_uart` file name. Point to `demo_io_vitis.py` as the starting point.
- [ ] **Remove the commented "inverted reset" block** (lines 74–79). The wrappers invert the reset.
- [ ] **Consider asking for the Address Editor addresses** (base address of each peripheral) in the report. This connects the block design to `xparameters.h`.

## Provided files

- [ ] **`mb_uart.c`:**
  - line 86: uninitialized `switches` (see Glaring issues);
  - the comment on line 99 ("If BTNU is pressed, blank the LEDs") doesn't match the code (`leds = uart_status`);
  - the status register comment (lines 33–42) should add bits 7 (TX FIFO empty) and 8 (RX FIFO full) from the updated axi spec;
  - the second seven-segment GPIO channel (dp/blank) is never written (line 84 is commented out); write `0` explicitly so the display isn't blanked by an undefined value;
  - the software debounce counts loop iterations (`BOUNCE_DELAY 10000`), so its delay depends on the loop time; note this in a comment;
  - there is no check of the TX FIFO full bit before echoing a character; a good place to show students why the status register exists;
  - the header says `mb_uart_test.c`; the file is `mb_uart.c`.
- [ ] **`demo_io_vitis.py`:** "componetn" (line 11); the comment "Python script to build the vitis" is incomplete; add a comment at the top showing how to run it (`vitis -s demo_io_vitis.py`).
- [ ] **`demo_io.c`:** fine. The comment "It is located: platform/sources/…" (lines 4 and 8) should use the actual 2024.1 path (`./demo_io/vitis/microblaze_io/...`).
- [ ] **`notes.md`** is an older version of `demo_io.md` (the "Demo 1" project, `/toolchain/Xilinx` path) and is in the student repo. Move it to the instructor repo or delete it so students don't follow the wrong instructions.

## passoff.py

- [ ] **No source files are checked.** Every rule has `[]` as its input files. Add the committed files (see the deliverables item), e.g. `["demo_io.xdc", "demo_io_bd.tcl"]` for `build_demo_io` and `["custom.c"]` for `build_custom_vitis`.
- [ ] **Timeouts.** `add_Makefile_rule` defaults to 10 minutes. A MicroBlaze implementation run can come close to that on slower machines, and the platform build in Vitis also takes several minutes. Pass a longer `timeout_seconds` for the Vivado rules (e.g., 30 minutes).
- [ ] **Check the logs** (e.g., `build_demo_io.log`, `build_mb_uart.log`) and the bitfiles with the program loaded, if those are adopted.
- [ ] **Dependency order:** `build_custom_vitis` depends on the `mb_uart` platform from `build_mb_uart_vitis`; say so in the md (or make the makefile rule depend on it).

## report.md

The report has no assignment-specific questions ("None - just get the system to work :)"). The commented notes ask for resource utilization and a more involved report. Suggested questions:

- [x] A resource utilization table for `mb_uart` (LUTs, FFs, BRAM, DSP), with the share used by the MicroBlaze versus your `uart_axi` (use the hierarchical utilization report). *Resolved:* report.md question 1 has a table (total, `microblaze_0`, `uart_axi`); microblaze.md explains the GUI Hierarchy view and the `report_utilization -hierarchical` Tcl.
- [x] The base address and address range of each AXI peripheral from the Address Editor. *Resolved:* report.md question 2 has an address table for the five peripherals, noting that the `XPAR_*_BASEADDR` constants come from it.
- [x] A description of the custom application and how to use it (buttons, switches, terminal input). *Resolved:* report.md question 3; microblaze.md's custom application section says it will be described in the report.
- [ ] The worst negative slack of the `mb_uart` design and its clock frequency.
- [x] A screenshot of the finished block diagram (`mb_uart_bd.png`), checked by passoff. *Resolved:* microblaze.md says how to capture it, report.md question 4 embeds it, and passoff checks that it is tracked.
- [ ] What happens when you type faster than the program can echo (or paste a long string into the terminal)? Which status bits show it? (This connects the FIFO depth and overflow bits from the axi lab to software.)
