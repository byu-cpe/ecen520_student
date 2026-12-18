# ECEN 520 - Advanced Digital Design

This repository contains the lecture schedule (including links to lecture summaries), descriptions of the assignments, and code necessary for completing the assignments for ECEN 520.

* [Lecture Schedule](#lecture-schedule)
* [Assignments](#assignments)

## Lecture Schedule


<!-- The pptx tags are for linking power point files to lecture mapping. A claude skill will use this to create a schedule page on canvas with the power point linked. -->

<!-- Future change:
- Move pipelining lecture closer to timing.
- Need to reduce the clock domain crossing/handsaking/xilinx CDC lecture down by one
- Combine the AXI lectures into one
- Arithmetic #1 needs better reading (base arithmetic without HDL). Better quiz questions
- Need to describe CLB much earlier in semester to give overview of FPGA.
-->

| Week | Date | Lecture |
| --- | --- | --- |
| 1  | 9/2/2026   | [Class Overview](./lectures/class_overview.md) |
|    | 9/4/2026   | [SystemVerilog Review](./lectures/system_verilog_overview.md)  | <!-- pptx=sv_overview.pptx -->
| 2  | 9/7/2026   | Holiday - No Class |
|    | 9/9/2026   | [Behavioral SystemVerilog](./lectures/system_verilog_sequential.md) | <!-- pptx=sv_behavioral.pptx -->
|    | 9/11/2026  | [FSM Design](./lectures/fsm_design.md)  | <!-- pptx=sv_fsm.pptx -->
| 3  | 9/14/2026  | [FSM Output Glitches and State Encoding](./lectures/glitches.md) | <!-- pptx=sv_fsm_glitch_encoding.pptx -->
|    | 9/16/2026  | [RTL Design using ASM Diagrams](./lectures/rtl_asmd.md)| <!-- pptx=asmd.pptx -->
|    | 9/18/2026  | [HDL Synthesis](./lectures/hd_synthesis.md) | <!-- pptx=synthesis.pptx -->
| 4  | 9/21/2026  | [SystemVerilog Testbenches](./lectures/testbenches.md)| <!-- pptx=testbenches.pptx -->
|    | 9/23/2026  | [Functions, Tasks, Threads, generate](./lectures/functions_tasks.md) | <!-- pptx=function_tasks_threads.pptx -->
|    | 9/25/2026  | [SystemVerilog Types](./lectures/systemverilog_types.md) | <!-- pptx=sv_types.pptx -->
| 5  | 9/28/2026  | [Memories](./lectures/memories.md) | <!-- pptx=memories.pptx -->
|    | 9/30/2026  | [SPI Controller](./lectures/spi.md) | <!-- pptx=spi_overview.pptx -->
|    | 10/2/2026  | [Timing overview and review](./lectures/timing_overview.md) | <!-- pptx=basic_timing.pptx -->
| 6  | 10/5/2026  | [Clock Skew](./lectures/clock_skew.md) | <!-- pptx=clock_skew.pptx -->
|    | 10/7/2026  | [FPGA Clock Resources (MMCM)](./lectures/xilinx_clocking.md) | <!-- pptx=xilinx_clocking.pptx -->
|    | 10/9/2026  | [FPGA Clock Timing reports](./lectures/xilinx_timing.md) | <!-- pptx=timing_analysis.pptx -->
| 7  | 10/12/2026 |  **Exam #1** |
|    | 10/14/2026 | [Reset timing and strategies](./lectures/reset_strategies.md) | <!-- pptx=reset_strategies.pptx -->
|    | 10/16/2026 | [Metastability & Synchronizer design](./lectures/metastability.md) | <!-- pptx=metastability.pptx -->
| 8  | 10/19/2026 | [Clock domain crossing](./lectures/clock_crossing.md) | <!-- pptx=clock_domain_crossing.pptx -->
|    | 10/21/2026 | [Handshaking and Data Transfer](./lectures/handshaking.md) | <!-- pptx=handshaking.pptx -->
|    | 10/23/2026 | [AMD clock domain crossing (CDC) IP](./lectures/CDC.md) | <!-- pptx=xilinx_cdc.pptx -->
| 9  | 10/26/2026 | [Pipelining and Retiming](./lectures/pipelining.md) | <!-- pptx=pipelining.pptx -->
|    | 10/28/2026 | [AXI Bus](./lectures/axi.md) | <!-- pptx=axi.pptx -->
|    | 10/30/2026 | [AXI Bus part 2](./lectures/axi.md) |
| 10 | 11/2/2026  | [IP Integration](./lectures/ip_integration.md) | <!-- pptx=ip_integration.pptx -->
|    | 11/4/2026  | [Digital Arithmetic #1](./lectures/arith1.md) | <!-- pptx=arithmetic.pptx -->
|    | 11/6/2026  | [Digital Arithmetic #2](./lectures/arith2.md) |
| 11 | 11/9/2026  | **Exam #2** |
|    | 11/11/2026 | [CLB Blocks](./lectures/clb.md) | <!-- pptx=clb.pptx -->
|    | 11/13/2026 | [IO Resources](./lectures/io.md) | <!-- pptx=io.pptx -->
| 12 | 11/16/2026 | [DSP Blocks](./lectures/dsp.md) | <!-- pptx=dsp.pptx --> <!-- ChipIR test - Brigham teach (DSP) -->
|    | 11/18/2026 | [ASIC Design (Tomoo)](./lectures/asic-design.md) | <!-- ChipIR test, I am gone -->
|    | 11/20/2026 | No Class | <!-- ChipIR test, I am gone. -->
| 13 | 11/23/2026 | MicroBlaze Assignment Preparation |
|    | 11/25/2026 | No Class - Thanksgiving Break |
|    | 11/27/2026 | No Class - Thanksgiving Break |
| 14 | 11/30/2026 | [DDR](./lectures/ddr.md) | <!-- pptx=ddr.pptx -->
|    | 12/2/2026  | [VHDL](./lectures/vhdl1.md) | <!-- pptx=vhdl1.pptx -->
|    | 12/4/2026  | [VHDL 2](./lectures/vhdl2.md) | <!-- pptx=vhdl2.pptx -->
| 15 | 12/7/2026  | [Alternative HDLs](./lectures/alt_hdl.md) |
|    | 12/9/2026  | Trends in HDL design, Review for Exam (last day of class) |
| **Week 16**|  |
| 16 | 12/16/2026 | Final Exam in class (Wed, 11:00 AM - 2:00 PM) |



<!--
Suggested changes to schedule:
* Teach SV types before the testbenches and functions/tasks (it is longer and can bleed over to the shorter lectures)

Possible lectures
* Lecture on double data rate and serializer/deserializer (LVDS) - see Brigham's shift register design
* Dedicated lecture on implementation, constraints, and timing analysis
* Dedicated lecture on Verilog vs. SystemVerilog (how to code in Verilog)
  (this seemed to be weak and skipped this time)

Other Lectures: 
* ILA (Integrated Logic Analyzer)
* Simulation Coverage
* Assertions
* [Alternative HDLs](./lectures/alt_hdl.md)
* [Wishbone Bus](./lectures/wishbone.md)

Other Assignments:
* Use a serializer and LVDS for (double data rate? - See Brigham's shift register design)

[VHDL Part 1](./lectures/vhdl1.md)
[VHDL Part 2](./lectures/vhdl2.md)
[Poor Design Practice](./lectures/poor_practice.md)
[Verification with UVM](./lectures/uvm.md)
Cliff Cummings, Sunburst (UVM/SV)
-->


## Assignments

All assignments must be submitted on a classroom GitHub repository. 
Review the [assignment mechanics](./resources/assignment_mechanics.md) page to learn how to properly submit your assignments.
Assignments are due at midnight the day they are listed in the table below (unless otherwise noted).

| # | Due Date | Name | Directory/Lab Tag | 
| ---- | --- | ----| ----|
| 1 | 9/10/2026 | [UART Transmitter-Simulation](./tx_sim/UART_Transmitter_sim.md) | `tx_sim` |
| 2 | 9/17/2026 | [UART Transmitter-Synthesis and Download](./tx_download/tx_download.md) | `tx_download` |
| 3 | 9/24/2026 | [UART Receiver Simulation](./rx_sim/UART_Receiver_sim.md) | `rx_sim` |
| 4 | 10/1/2026 | [UART Synthesis and Download](./rx_download/UART-Receiver_synth.md) | `rx_download` |
| 5 | 10/8/2026 | [SPI Controller-Simulation](./spi_cntrl/SPI_cntrl.md) | `spi_cntrl` |
| 6 | 10/15/2026 | [SPI Controller-Download](./spi_download/spi_download.md) | `spi_download` |
| 7 | 10/22/2026 | [BRAM](./bram/bram.md) | `bram` |
| 8 | 10/29/2026 | [BRAM-Download](./bram_download/bram_download.md) | `bram_download` |
| 9 | 11/5/2026 | [MMCM Clocking](./mmcm/mmcm.md) | `mmcm` |
| 10 | 11/16/2026<sup>1</sup> | [AXI](./axi/axi.md) | `axi` |
| 11 | 11/24/2026<sup>1</sup> | [MicroBlaze](./microblaze/microblaze.md) | `microblaze` |
| 12 | 12/7/2026 (10:50 am) | [DDR](./ddr/ddr.md) | `ddr` |
| 13 | 12/10/2026 (midnight) | [Personal Project](./project/project.md) | `project` |

<sup>1</sup>These due dates are not at the conventional Thursday time.

<!--
[VGA Controller (VHDL)](./vga/vga.md) `vga`
[Project](./project/project.md) `project`
-->