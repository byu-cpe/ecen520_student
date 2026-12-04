# SPI
 
In this assignment, you will create a [SPI](https://en.wikipedia.org/wiki/Serial_Peripheral_Interface) controller for communicating with a SPI device.

The SPI protocol is used extensively in embedded systems as a way to control external devices using a simple serial protocol. 
There are two devices on the Nexys 4 board that use the SPI protocol (each on a different SPI bus): an accelerometer and a QSPI flash memory. 
We will use the controller in the next assignment to communicate with the accelerometer.
The SPI protocol is similar to the UART in that it transfers data serially between two devices. 
The primary difference between SPI and the UART is that SPI includes a clock to synchronize the transfer of data bits and provides simultaneous transmit and receive.
This allows devices to communicate without agreeing ahead of time on the baud rate.

**Note on Terminology**

Many technical protocols including SPI were originally defined using the terms "master" and "slave" to represent the relationship between different devices in the protocol.
"Master" devices are usually in control of an operation or communication protocol and "slave" devices are designed to respond to the master.
There is a growing effort to replace this master/slave terminology due to its reference to human slavery
(see [here](https://www.allaboutcircuits.com/news/how-master-slave-terminology-reexamined-in-electrical-engineering/), [here](https://learn.sparkfun.com/tutorials/serial-peripheral-interface-spi/all), and [here](https://en.wikipedia.org/wiki/Master/slave_(technology))).
Several proposed alternatives have been made for these terms in the context of SPI.
For the purposes of this assignment, the term "Main" will be used for the term "Master" and the term "Subnode" will be used for the term "Slave" as described by the [Analog Devices](https://www.analog.com/en/analog-dialogue/articles/introduction-to-spi-interface.html) SPI overview (since we will be talking to an Analog Devices device).
While these terms are not perfect, they retain the "M" letter and the "S" letter from the original terms and thus are consistent with the pin names of the SPI protocol.
Other terminology has been proposed, and it can sometimes be difficult to reconcile the terminology from different devices and data sheets.

<!-- 
## SPI Controller

The first task for this assignment is to create a generic SPI controller that can be used to support a variety of application specific controllers.
The SPI controller is responsible for communicating with SPI "Subnode" sharing the SPI bus.
Review online resources to become intimately familiar with the SPI protocol ([wikipedia](https://en.wikipedia.org/wiki/Serial_Peripheral_Interface),
[Analog Devices](https://www.analog.com/en/analog-dialogue/articles/introduction-to-spi-interface.html), and
[circuit basics](https://www.circuitbasics.com/basics-of-the-spi-communication-protocol/)).
The SPI protocol is a serial protocol that involves the following four signals: a clock (`SCLK`), a chip select (`/CS`), data out or `MOSI` (Main out, subnode in), and data in or `MISO` (Main in, subnode out).
Only one main controller may exist on the SPI bus but multiple sub-nodes may share the bus.
The controller drives the `SCLK`, `/CS`, and `MOSI` signals.
The sub-nodes drive the `MISO` signal.
As a serial protocol, data is shifted one bit per clock cycle.
Unlike the UART, data is being written and read at the same time.
The use of two data signals, `MISO` and `MOSI` allow this full duplex communication to occur.

The controller you design will need to generate the `SPI_SCLK` signal used by the subunits.
This clock is not continuous as with a conventional clock and will only toggle during a transaction.
When there is no transaction, the signal should be low.
There is a control bit `CPOL` that determines the polarity of the idle `SPI_SCLK`.
We will assume `CPOL` = 0 meaning that SCLK is low when no transactions are in process.
The `SPI_SCLK` signal will toggle at a much slower rate than our input 100 MHz clock.
For the [accelerometer](https://www.analog.com/media/en/technical-documentation/data-sheets/ADXL362.pdf) we are using, the maximum frequency of the `SPI_SCLK` is 8 MHz (a minimum clock period of 125 ns, with the clock low and clock high phases each 50 ns or longer).  
Your controller will need to generate the desired `SPI_SCLK` frequency based on a parameter, `SCLK_FREQUENCY`.
Like the UART, you will need to have a state that is multiple clock cycles long for each phase of the `SPI_SCLK` signal.
You will determine the number of clock cycles for each phase of `SPI_SCLK` by the `SCLK_FREQUENCY` and `CLK_FREQUENCY` module parameters (`PHASE_CNT = CLK_FREQUENCY / (2 * SCLK_FREQUENCY)`).
For example, with the default parameters (100 MHz clock, 500 kHz `SCLK`) each phase is 100 clock cycles long.

A transaction with the controller proceeds as follows (this assumes `CPHA` = 0):
  1. The user asserts `start` in the IDLE state. The controller drives `/CS` low and places the first data bit on `MOSI`.
  2. `SCLK` is held low for one phase and then driven high. The subnode samples `MOSI` and the controller samples `MISO` on this rising edge of `SCLK`.
  3. `SCLK` is held high for one phase and then driven low. On this falling edge the controller shifts the next bit onto `MOSI` (and the subnode shifts the next bit onto `MISO`). The `sample` output is asserted for one clock cycle at the end of each high phase to indicate that one bit has been transferred.
  4. Steps 2 and 3 repeat for as long as `start` remains asserted.
  5. If `start` is low at the end of a low phase, the controller drives `/CS` high and returns to IDLE.

**Important:** the controller does *not* count bits.
The user of the controller is responsible for holding `start` high and counting the `sample` pulses to determine when a byte has been transferred (i.e., 8 `sample` pulses for an 8-bit transfer).
To end the transaction after the last bit, deassert `start` after the last `sample` pulse.
To continue with another byte without releasing `/CS` (a multi-byte transfer), keep `start` high and assert `load` with the next byte on `data_to_send` during the same clock cycle as the last `sample` pulse of the current byte.
The provided testbench demonstrates both single-byte and multi-byte transfers.

Create a controller with the name `spi_cntrl.sv` that has following top-level ports and parameters:

| Port Name | Direction | Width | Function |
| ---- | ---- | ---- | ----  |
| clk | Input | 1 | Clock |
| rst | Input | 1 | Reset |
| start | Input | 1 | start a transfer |
| end | Input | 1 | end a transfer |
| load | Input | 1 | Load a new value into the shift register |
| data_to_send | Input | SHIFT_REG_WIDTH | Data to send to subunit |
| spi_miso | Input | 1 | SPI MISO signal |
| data_received | Output | SHIFT_REG_WIDTH | Data received on the last transfer |
| busy | Output | 1 | Controller is busy |
| sample | Output | 1 | One clock cycle pulse at the end of each `SCLK` high phase (one pulse per bit transferred) |
| spi_sclk | Output | 1 | SCLK output signal |
| spi_mosi | Output | 1 | MOSI output signal |
| spi_cs | Output | 1 | CS output signal |

| Parameter Name | Default Value | Purpose |
| ---- | ---- | ---- |
| CLK_FREQUENCY | 100_000_000 | Specify the clock frequency of the board |
| SCLK_FREQUENCY  | 500_000 | Specify the frequency of the SCLK |
| SHIFT_REG_WIDTH  | 8 | Specify the width of the shift register |
| MSB_FIRST  | 1 | Specify the bit order (1 = MSB first, 0 = LSB first) |

Create your SPI controller from the following ASMD diagram:

![SPI Transaction](./spi_cntrl_asmd.png)

The diagram shows the shift operations for LSB-first (`MSB_FIRST` = 0).
The numbered footnotes give the corresponding operations for MSB-first (`MSB_FIRST` = 1, the default).

The following notes provide more details for the ASMD diagram:
* Internal Registers:
  * The internal counter `sclk_cnt` counts the number of clock cycles for each phase of the `SPI_SCLK` signal. A constant `PHASE_CNT` determines how many clock cycles are needed and is computed from the `CLK_FREQUENCY` and `SCLK_FREQUENCY` parameters.
  * The internal register `data_o_sr` is a shift register used to shift data from the controller to the subnode. It is loaded when `start` is asserted in the IDLE state and when `load` is asserted at the end of the SCLK_HIGH state (i.e., in the same clock cycle that `sample` is asserted). Otherwise it shifts by one bit at the end of each SCLK_HIGH state.
  * `data_received` is a shift register that captures `spi_miso` at the end of each SCLK_LOW state (the rising edge of `SCLK`). After the last bit of a byte, `data_received` holds the complete byte by the time the final `sample` pulse is asserted.
  * `spi_sclk` is a single-bit register that is used for the SPI clock output. It should be reset into the low state. It is set when transitioning between states. It is a register to avoid glitches.
  * `spi_cs` is a single-bit register that is used for the SPI chip select output. It should be reset into the high state. It is set when transitioning between states. It is a register to avoid glitches.
* Inputs:
  * `start` initiates a transfer when asserted in the IDLE state.
  * `end` signals the end of a transfer and returns to the IDLE state.
* Outputs:
  * `busy` indicates that the controller is busy and is asserted in the non-IDLE states.
  * `sample` is asserted for one clock cycle when the SCLK_HIGH state ends.
  * `spi_mosi` is driven from the MSB or LSB of the shift register depending on the `MSB_FIRST` parameter. Since it is derived from a shift register it will not have glitches 
  
  -->

<!-- 
Your controller should generate the `/CS`, `SCLK`, and `MOSI` signals as shown in the following SPI transaction diagram:
![SPI Transaction](./spi_transaction.jpg) 

The reading/writing of a byte will require multiple phases as follows:
  1. `/CS` is driven low and valid data (MSB) is driven by the Main on to `MOSI`. If the subunit is sending data, it will drive the MSB of its data.
  2. `CLK` is driven high. The subunit will sample `MOSI` on this low to high transition and the controller will sample the `MISO` signal. 
  3. `CLK` is driven low. Both the controller and the subunit change the values on the `MOSI` and `MISO` signals to make sure that the setup and hold times are met for the next transition of `CLK`.
  4. The controller performs steps 2 and 3 for the remaining 7 bits of the byte.
  5. In the final phase, drives `/CS` high to end the transaction. 

When the transaction is over, the controller will have received an 8-bit value that it received from the subunit.
Note that this description assumes the control signal `CPHA` = 0 meaning that data is sampled by the subunit on the rising edge and sampled by the Main controller on the falling edge.
-->

<!--
Two control bits determine the operating mode of the procotol: `CPOL` and `CPHA`.
The `CPOL` determines the polarity of the clock during the IDLE phase and the `CPHA` determines the clock phase for data transfers.
Design your controller to operate with `CPOL` = 0 and 

Your controller should also support multi-byte transfers by initiating a new transaction immediately after the previous transaction.
An input signal named `hold_cs` will be used to determine whether you should continue the transaction with another byte or end the transaction and return `/CS` to high.
Multi-byte transfers within a single transaction will be required for the accelerometer as shown in the figure below.
In this figure three single byte transfers are performed with `/CS` held low for the entire transaction.

![Multi Byte Transaction](./adxl362_spi_read.jpg)


When building your controller make sure you put flip-flops on the output signals `SPI_SCLK`, `SPI_MOSI`, and `SPI_CS` to remove any glitches from the signal.
-->

<!--
**Note:** We have not talked about ASMD diagrams yet so you can ignore the instructions for creating ASMD diagrams.

Begin by creating an ASMD diagram of your SPI controller. 
Carefully review your ASMD diagram to make sure that your FSM and datapath are clearly defined.
You will need to include a copy of your ASMD diagram in your final submission.
Once you are satisfied with your ASMD diagram, create the HDL for your controller.

When designing yoru controller, use the following Verilog 2001/SystemVerilog constructs when you create your controller:
* Use the 'logic' data type
* Use the C-like port specification syntax
* Verilog 2001 parameter declaration and specification
* An enumerated type for your state values  
-->

<!-- ### SPI Testbench

A testbench named [spi_cntrl_tb.sv](spi_cntrl_tb.sv) has been created for you to test your controller.
This testbench also instances the SPI subnode simulation model ([spi_subunit.sv](spi_subunit.sv)), so you will need to compile this file with your testbench.
Create a makefile rule named `sim_spi_cntrl` that generates a log file named `sim_spi_cntrl.log`.
The testbench prints `Error:<spi_cntrl_tb>` whenever a received byte does not match the expected value, and the passoff script checks the log file for this message.
Make sure there are no errors in your controller before proceeding.
 -->

<!-- 
Once you have created your SPI controller, create a testbench named `spi_cntrl_tb.sv` to simulate transactions with your controller.
I have provided a [simulation model](./spi_subunit.sv) for you that simulates a SPI subnode.
Instance your SPI controller and the provided simulation model and connect the two together.
Design your testbench to do the following:
  * Make the top-level testbench parameterizable with the two top-level parameters.
  * Generate a free oscillating clock and run the clock for several cycles before setting any inputs to your receiver.
  * Provide initial values for the inputs to your receiver (without starting a transaction)
  * Issue a reset by waiting a few clock cycles, issuing the reset for a few clock cycles, and then deasserting the reset
  * Send at least 10 bytes over SPI as single byte transfers. You should create a task to perform this transfer.
    * Transmit a random 8-bit value for each transaction and print the value you are transmitting
    * Print the value of the data received from the transaction from the subnode
    * Check to make sure the character you sent is the character you received. Print a message that you correctly received the character you sent or print that an error occurred.
  * Send at least 5 transactions that are multi-byte transfers
    * Make sure that the data you send is the data that is received
  * End your simulation with `$stop`

Create a makefile rule named `sim_spi_cntrl` that will run your testbench with the default parameters.
In addition, create a makefile named `sim_spi_cntrl_100` that runs the same testbench but using 100_000 as the `SCLK_FREQUENCY` parameter.
 -->

## ADXL362 SPI Controller

The primary task of this assignment is to create a SPI controller for the ADXL362.
This controller is not general purpose and will not be used for other SPI devices.
This SPI controller will be responsible for communicating read and write commands to the ADXL362 accelerometer.

Review online resources to become intimately familiar with the SPI protocol ([wikipedia](https://en.wikipedia.org/wiki/Serial_Peripheral_Interface),
[Analog Devices](https://www.analog.com/en/analog-dialogue/articles/introduction-to-spi-interface.html), and
[circuit basics](https://www.circuitbasics.com/basics-of-the-spi-communication-protocol/)).
The SPI protocol is a serial protocol that involves the following four signals: a clock (`SCLK`), a chip select (`/CS`), data out or `MOSI` (Main out, subnode in), and data in or `MISO` (Main in, subnode out).
Only one main controller may exist on the SPI bus but multiple sub-nodes may share the bus.
The controller drives the `SCLK`, `/CS`, and `MOSI` signals.
The sub-nodes drive the `MISO` signal.
As a serial protocol, data is shifted one bit per clock cycle.
Unlike the UART, data is being written and read at the same time.
The use of two data signals, `MISO` and `MOSI` allow this full duplex communication to occur.

The controller you design will need to generate the `SPI_SCLK` signal used by the subunits.
This clock is not continuous as with a conventional clock and will only toggle during a transaction.
When there is no transaction, the signal should be low.
There is a control bit `CPOL` that determines the polarity of the idle `SPI_SCLK`.
We will assume `CPOL` = 0 meaning that SCLK is low when no transactions are in process.
The `SPI_SCLK` signal will toggle at a much slower rate than our input 100 MHz clock.
For the [accelerometer](https://www.analog.com/media/en/technical-documentation/data-sheets/ADXL362.pdf) we are using, the maximum frequency of the `SPI_SCLK` is 8 MHz (a minimum clock period of 125 ns, with the clock low and clock high phases each 50 ns or longer).  
Your controller will need to generate the desired `SPI_SCLK` frequency based on a parameter, `SCLK_FREQUENCY`.
Like the UART, you will need to have a state that is multiple clock cycles long for each phase of the `SPI_SCLK` signal.
You will determine the number of clock cycles for each phase of `SPI_SCLK` by the `SCLK_FREQUENCY` and `CLK_FREQUENCY` module parameters (`PHASE_CNT = CLK_FREQUENCY / (2 * SCLK_FREQUENCY)`).
For example, with the default parameters (100 MHz clock, 500 kHz `SCLK`) each phase is 100 clock cycles long.

The SPI specification requires that CS is high or at least 20 ns.
Create a constant named `CS_DELAY` that determines the number of clock cycles CS should remain high before starting a new transaction.

<!-- You will create another module that instances your SPI controller and adds additional logic to control the accelerometer on the Nexys4 board. 
Links to the accelerometer are listed below for your convenience.
-->

The ADXL362 accelerometer uses a three byte transfer to perform a read or a write to/from its registers (see figures 36 and 37 of the [data sheet](https://www.analog.com/media/en/technical-documentation/data-sheets/ADXL362.pdf)). 
You will need to support both write and read register operation as described below.
Create your controller module in a file named `adxl362_cntrl.sv` and create the following top-level ports:

| Port Name | Direction | Width | Function |
| ---- | ---- | ---- | ----  |
| clk | Input | 1 | Clock |
| rst | Input | 1 | Reset |
| start| Input | 1 | start a transfer |
| read | Input | 1 | Indicates type of operation (0=write/1=read) |
| write_data | Input | 8 | Data to send to controller |
| address | Input | 8 | Address for data transfer |
| busy | Output | 1 | Controller is busy |
| done | Output | 1 | One clock cycle signal indicating that the transfer is done and the received data is valid |
| read_data | Output | 8 | Data received on the last transfer |
| spi_miso | Input | 1 | SPI MISO signal |
| spi_sclk | Output | 1 | SCLK output signal |
| spi_mosi | Output | 1 | MOSI output signal |
| spi_cs | Output | 1 | CS output signal |

| Parameter Name | Default Value | Purpose |
| ---- | ---- | ---- |
| CLK_FREQUENCY | 100_000_000 | Specify the clock frequency of the board |
| SCLK_FREQUENCY  | 500_000 | Specify the frequency of the SCLK |

<!-- Your controller will instance the generic SPI controller you developed earlier.
You will need to create a state machine in your controller design to implement the three byte transfer using the SPI controller (i.e., send one byte, send second byte, and so on for three bytes).
-->

Create your state machine based on the ASMD diagram shown below.

![ASMD Diagram](./adxl_cntrl_asmd.png)

When the `start` signal is asserted read the `read` signal to determine what type of operation to perform.
If `read` is asserted, perform a read sequence.
If `read` is de-asserted, perform a write sequence. 
These sequences are as follows:

  * Write register (when `read` is not asserted)
    * Byte 0: write register (0x0a) command that tells the adxl362 that you will be performing a WRITE
    * Byte 1: 8-bit address (taken from the `address` input)
    * Byte 2: Data to write (taken from `write_data`)
  * Read register (when `read` is asserted)
    * Byte 0: read register (0x0b) command that tells the adxl362 that you will be performing a READ
    * Byte 1: 8-bit address (taken from the `address` input)
    * Byte 2: Don't care (capture the byte received on this operation)

All three bytes must be sent within a single transaction (i.e., `/CS` stays low for all 24 bits).
<!-- Since the SPI controller does not count bits, your state machine will need to count the `sample` pulses from the SPI controller:
hold the SPI controller's `start` signal high for the entire transaction, assert `load` with the next byte at the 8th and 16th `sample` pulses, and deassert `start` after the 24th `sample` pulse.
-->
Assert `done` for one clock cycle when the SPI controller returns to IDLE, at which point `read_data` holds the byte received during byte 2.




### ADXL362 Testbench

Create a testbench of your controller named `adxl362_cntrl_tb.sv` that tests the operation of your ADXL362 controller.
This testbench should be designed as follows:
* Make the top-level testbench parameterizable with the two top-level parameters.
* Create a free-running clock
* Instance your `adxl362_cntrl` module
* Instance the [ADXL362 simulation](./adxl362_model.sv) model
  * attach the SPI signals from the design to the SPI signals of the simulation model
* Perform the following sequence of events for your testbench:
  * Execute the simulation for a few clock cycles without setting any of the inputs
  * Set default values for the inputs (`rst`, `start`, `read`, `address`, and `write_data`)
  * Wait for a few clock cycles, assert `rst` for a few clock cycles, and deassert `rst`
  * Perform the following operations within your testbench by setting the address and data_to_send:
    * Read the DEVICEID register (0x00). Should get 0xAD
    * Read the PARTID register (0x02). Should get 0xF2
    * Read the STATUS register (0x0B). Should get 0x41
    * Write the value 0x52 to register 0x1F for a soft reset (the simulation model will print the value it received)
  * For each read, check the value in `read_data` when `done` is asserted.
    Print a message indicating that the correct value was received, or print a message that includes the string `Error:<adxl362_cntrl_tb>` if the value is incorrect
    (the passoff script checks `sim_adxl362.log` for this string).
  * End your simulation with `$stop`

Make sure your design successfully passes this testbench.
Add a makefile rule named `sim_adxl362` that performs this simulation from the command line and generates a log file named `sim_adxl362.log`.
This rule will need to compile `adxl362_cntrl.sv`, `adxl362_model.sv`, and `adxl362_cntrl_tb.sv`.
 <!-- (the `sim_adxl362_100` rule should be used to set the `SCLK_FREQUENCY` parameter to 100_000). -->

### Synthesis of SPI Controller Module

Before using these modules in a top-level design (next assignment), it is important to make sure that your SPI ADXL362 controller synthesize properly.
Create a makefile rule named `synth_adxl362_cntrl` that performs "out of context" synthesis of the `adxl362_cntrl` module (which includes your `spi_cntrl` module).
Generate a log file named `synth_adxl362_cntrl.log` and a .dcp file named `adxl362_cntrl_synth.dcp`.
Make sure all synthesis warnings and errors are resolved before submitting your assignment.
If you made any changes to your modules to resolve synthesis errors, rerun both testbenches to make sure your modules still operate correctly.

Once you have synthesized your design, open the .dcp file in Vivado to view the schematic of the synthesized design.
You can view the schematic by running `vivado` in GUI mode and typing the following command in the Tcl console: ```open_checkpoint adxl362_cntrl_synth.dcp```
At this point the device view is shown.
Select Tools->Schematic to view the schematic of the design.
Take a screenshot of the schematic and name the file `adxl362_cntrl.png`.
<!-- Double click on the 'spi_cntrl' instance to view the schematic of the SPI controller.
Take a screenshot of the schematic and name the file `spi_cntrl.png`. -->
Commit the screenshot to your repository (the passoff script checks that they are tracked).

<!--
## Preliminary Synthesis

Although we will not be downloading this design in this assignment, it is important to perform a preliminary synthesis step on these modules to identify any synthesis problems.
Create a makefile rule named `synth_adxl362_cntrl` that performs "out of context" synthesis on this module (see the [instructions](../rx_sim/UART_Receiver_sim.md#receiver-synthesis) on how to do this).
Make sure all synthesis warnings and errors are resolved before submitting your assignment.
-->
                                      
**Resources:**
  * [Nexys DDR user guide](https://digilent.com/reference/_media/reference/programmable-logic/nexys-4-ddr/nexys4ddr_rm.pdf)
  * [ADXL362 Product Page](https://www.analog.com/en/products/adxl362.html)
  * [ADXL362 Data Sheet](https://www.analog.com/media/en/technical-documentation/data-sheets/ADXL362.pdf)

## Submission and Grading

1. Add all required makefile rules described above (see `passoff.py` for details): `sim_adxl362`, and `synth_adxl362_cntrl`
2. Commit the `adxl362_cntrl.png` schematic screenshot
3. Complete the `report.md` file with the required information

<!--
12, 6.5, 4.5, 12, 13, 4, 10, 9, 5, 6, 6, 6, 6, 3

- Students struggled with the meaily outputs of this ASMD. Maybe some instructions on this
- A lot of students had problems where the localparam overflowed. Need to give a warning about this.
- I think a text description of an SPI transaction would've been helpful. The explanations for each of the signals was very brief and didn't provide much information on what the signal was supposed to do. Because of my lack of exposure to protocols like this, it made it hard to know what data was being loaded when load was asserted, for example. Have a resource of what was supposed to happen in the system would've been helpful, since all I had to go off of was code that I wrote.
- Come up with some "discussion" or exploration exercise as part of the readme.md
- It is hard to follow their testbenches. Need to provide more constraints so that I can follow and see that what was recieved is what was sent (prehaps have them provide such a statement in the testbench output)
-->
