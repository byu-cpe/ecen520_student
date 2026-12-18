
# Personal Project


In this assignment you are to create your own personal project that demonstrates the integration of external IP.
The intent of this assignment is for you to be creative and demonstrate your ability to integrate existing HDL cores.
Further, you are required to use AI tools in anyway possible to help with your design.
The minimum requirements you for this assignment are:
* You must include at least one of the modules you created in this class (UART, SPI, BRAM, etc.)
* You must use at least one module that you get form somewhere else (e.g. AMD cores, [opencores](https://opencores.org/), [fpga4fun](http://www.fpga4fun.com/), etc.)
* You must use AI in some way to help create a more complex design.

## AI Design

You are required to use AI tools in some way to help with your design.
There are no limits in how you use AI tools but you are required to describe in detail how you used them.
Feel free to explore various ways of using AI tools in the FPGA design process.
You may go so far as have AI generate the entire design from scratch or you may simply use AI for parts of it or to provide feedback or help with debugging.
AI may be used to explore interesting ideas and generate design options.
Note that you are responsible for the final design and its correctness so anything you create with AI must be validated and checked.

## Project Ideas

Create some project that is interesting to you and fits the requirements.
The intent is not to make this too time consuming but rather to make it fun and a good way to demonstrate your skills.
Feel free to contact me if you have any questions about the difficulty and feasibility of your project idea.
Here are a few project ideas that you might consider (it is fine if more than one student does any of these):

* Accelerometer logger: Use the accelerometer and log the accelerometer data into the DRAM. Transfer the data over the UART and save to a file (you can transmit binary data rather than ascii). 
* Display controller: Use the DDR to hold the contents of an image. Synchronize the access of data from the DDR and display the image on the VGA display. You will need a way to load the image data into the DDR
* Play sounds or record sound: there is hardware on the board to support recording and playback of sound. Consider using the OOB design described below to find cores for playing or recording sound.
* Interface with a PMOD or external circuit.

The sources for the default design that is configured on your board can be found at the digilent github for the [Nexys4 DDR board](https://github.com/Digilent/Nexys-4-DDR-OOB).
Consider browsing through this design to find interesting cores or ideas you may integrate. 
You are free to use anything in this repository.
You may want to browse through their [repositories](https://github.com/orgs/Digilent/repositories?type=all) to find other design examples or cores.

## Project Simulation

Create a top-level simulation testbench that demonstrates the primary functions of your design.
Create a makefile rule named `sim_top` that performs this simulation.

## Bitfile Generation

Create a synthesis script that will synthesis your design and generate a bitfile named `project.bit`.
Create a makefile rule `gen_bit` that performs this task.
Make sure your bitstream operates correctly on the board.

Note that your makefile must be able to make the design from scratch.
If your design requires any external dependencies, make sure they are included in your repository and makefile.
Make sure any required IP is downloaded, built, etc. as part of this makefile.
If your design does not build on its own you will not receive credit for the assignment.

## Submission

The following assignment specific items should be included in your repository:

1. Required Makefile rules:
  * `sim_top`
  * `gen_bit` that generates a bitfile named `project.bit`
2. Complete the [report.md](./report.md) file and answer all the questions


<!--
Time: 2.5, 7, 4, 2, 1, 8, 8.25, 1.75, 3, 6, 3, 20, 2, 4.5
Future: 
 - Require them to name their top-level design a certain way (for grading)
   - Within the project report, have them list the other files that were geenrated as part of the design
 - Require them to keep track of their prompts and the responses from AI. This will help them to understand how they used AI and how it helped them.
 - Require them to review the code and comment on the code that was generated
 - Require them to discuss what they thought of the code and the design process
- Add questions on number of synthesis steps, downloads, etc.

- Be more specific on the file names. 
- Require them to be very specific about how to run the design (buttons, baud rate, etc.) Many students didn't cinldue this information.
- Require some minimum complexity of IP (the tri-color LED core isn't really enough)
- Require them to put their non-ip file in the top level (not a sub directory) to simplify grading.
- Students struggled to find an IP. Need to find some good IP ideas to make it easier.
- It looks like a few students didn't put the IP generation process in the makefile. Need to add a rule that explicilty does this (add it to the passoff script)
-->