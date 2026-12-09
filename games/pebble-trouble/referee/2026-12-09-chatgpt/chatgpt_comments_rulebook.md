A **slip** is a piece of paper containing a letter (or a letter and attempt number, such as D.1) and a hidden numerical value.

A **slot** is a space on the table where you can put one slip. Think of it as a parking space for a slip.

There are exactly four memory slots throughout the game. However, not all of them need to be occupied.

## **Example 1: Computing D using three slots**

Suppose you have loaded A and B from the library.

Before computing D

# **A**

Slot 1

# **B**

Slot 2

# **—**

Slot 3

# **—**

Slot 4

&#x20;Compute D

After computing D

## **A**

Slot 1

## **B**

Slot 2

## **D.1**

Slot 3

## **—**

Slot 4

**Three occupied slots:** The secret die roll produces a mistake only on a 1.

The probability of a mistake is 1 in 6.

## **Example 2: Computing D using four slots**

Suppose you have loaded A, B **and C** from the library. You don't need C to compute D, but it is taking up memory space.

Before computing D

# **A**

Slot 1

# **B**

Slot 2

# **C**

Slot 3

# **—**

Slot 4

&#x20;Compute D

After computing D

## **A**

Slot 1

## **B**

Slot 2

## **C**

Slot 3

## **D.1**

Slot 4

**Four occupied slots:** The secret die roll produces a mistake on a 1, 2 or 3.

The probability of a mistake is now 1 in 2.

Simply keeping C in memory has tripled the probability of making a mistake!

## **When exactly do you roll the die?**

The dungeon master rolls the die only when the wizard chooses a legal Compute move.

| Occupied slots before computing | Occupied slots including the new answer | Die rolls causing a mistake    |
| ------------------------------- | --------------------------------------- | ------------------------------ |
| 0                               | —                                       | Cannot compute                 |
| 1                               | —                                       | Cannot compute                 |
| 2                               | 3                                       | 1                              |
| 3                               | 4                                       | 1, 2, 3                        |
| 4                               | —                                       | Cannot compute: memory is full |

This table applies to the classic six-vertex board.

There is no dice roll when loading, storing, forgetting, inspecting or opening the chest.

## **Why would anyone want to fill all four slots?**

Because forgetting a slip now might mean paying another coin to load it again later.

That is the central strategic dilemma of Pebble Trouble:

- Keeping extra slips in memory saves time and money later.
- Keeping extra slips in memory increases the chance of making a mistake.
- Inspecting calculations reduces uncertainty but costs money.

**I think the rulebook needs an explicit definition of both slip and slot, along with these two illustrated examples and the table.** It should never say simply "four slots" when it means "four occupied slots."
The **library is a storage area for slips, not slots.** It has unlimited room.

The **memory** is a separate area containing exactly four slots, each of which can hold one slip.

The rulebook should define four physical objects before explaining any moves.

An example of the library and memory during a round. Three memory slots are occupied.

## **Four definitions**

| Object  | Physical description                                                | Purpose                                                     |
| ------- | ------------------------------------------------------------------- | ----------------------------------------------------------- |
| Board   | A drawing of six labeled vertices and six arrows                    | Shows which calculations depend on which others.            |
| Slip    | A small piece of paper with a label and an associated secret number | Records a number or calculated answer.                      |
| Memory  | Four boxes drawn on a sheet of paper, called slots                  | Holds the slips the wizard is currently using.              |
| Library | A separate sheet of paper or area of the table                      | Holds saved slips indefinitely, without any capacity limit. |

## **Why do we need a library?**

Suppose you have successfully computed D, but you need to free up memory to compute E.

You have two choices:

- **Forget D:** Remove its slip from memory. If you haven't saved it, you will have to compute D again later.
- **Store D, then forget D:** Pay one coin to save a copy in the library, then remove the memory copy for free. Later, pay one coin to load D back into memory. You do not need to compute it again or roll the die again.

The library is completely reliable. Numbers saved there do not change or become corrupted. Slips in the library do not count toward the four-slot memory limit.

## **How the game begins**

| Location    | Contents                            |
| ----------- | ----------------------------------- |
| Board       | Six labeled vertices and six arrows |
| Library     | Three slips: A, B and C             |
| Memory      | Four empty slots                    |
| Score sheet | Zero coins spent                    |

**The mathematical purpose of the library is to provide reliable, unlimited external storage, in contrast to the wizard's limited working memory.**

I would put these definitions and the accompanying diagram at the very beginning of the rulebook, before describing the setup or legal moves.
