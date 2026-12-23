---- MODULE Slots ----
EXTENDS Naturals
VARIABLES sent, ack
Init == /\ sent = 0 /\ ack = 0
Next == \/ /\ sent < 2 /\ sent' = sent + 1 /\ UNCHANGED ack
        \/ /\ ack < sent /\ ack' = ack + 1 /\ UNCHANGED sent
        \/ /\ ack = 2 /\ UNCHANGED <<sent, ack>>
Safe == ack <= sent /\ sent <= 2
====
