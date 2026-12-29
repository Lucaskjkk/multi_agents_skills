# Architecture

Document status: ready

## Context and drivers

FR-1, FR-2 and NFR-1. A small embeddable library.

## Overview

One module, `app/inventory.py`, exposing the `Inventory` class.

## Components and boundaries

`Inventory` owns all state. Callers use `add`, `remove` and `count`.

## Technology choices

Python standard library (ADR-001).

## Cross-cutting concerns

Input validation in each method. No deployment or observability needed for an in-process library.

## Risks

Concurrent callers could race. Out of scope for now.
