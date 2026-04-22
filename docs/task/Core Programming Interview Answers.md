# 10 Concept Questions with Answers

## 1) Complexity: What do Big-O, Big-Theta, and Big-Omega describe, and how would you compare O(n log n) vs O(n^2) in practice?

Big-O describes an **asymptotic upper bound**, meaning how an algorithm grows at worst as input size increases. Big-Theta describes a **tight bound**, meaning the algorithm grows at that rate both above and below. Big-Omega describes an **asymptotic lower bound**, meaning the minimum growth rate.

In practice, `O(n log n)` scales much better than `O(n^2)` for large inputs. For example, with `n = 1000`, `n log n` is far smaller than `n^2`, so the performance gap becomes significant as data grows. However, asymptotic notation is not the whole story. Real performance also depends on constants, implementation details, memory access patterns, and input characteristics. A quadratic solution can still be acceptable for small datasets, but for larger workloads `O(n log n)` is usually the better choice.

## 2) Data structures: When would you choose an array/list, linked list, hash map, or tree? Give one trade-off for each.

An **array or dynamic list** is a good default when I need fast indexed access and efficient iteration. Its main trade-off is that insertions or deletions in the middle are expensive because elements must be shifted.

A **linked list** is useful when insertions and deletions are frequent and I already have a reference to the node. Its trade-off is poor cache locality and slow traversal, since accessing an element usually requires walking through the list.

A **hash map** is the best choice when I need fast lookup by key, such as dictionaries, counters, caches, or in-memory indexing. Its trade-off is higher memory usage and the possibility of collisions, which can affect performance.

A **tree** is preferable when ordering matters, such as sorted traversal, range queries, or hierarchical data. Its trade-off is higher implementation complexity and typically slower lookup than a hash map in average cases.

The right choice depends less on theory alone and more on access patterns, update frequency, ordering needs, and memory behavior.

## 3) Immutability & state: What’s the difference between mutable and immutable data? Why can immutability simplify reasoning and concurrency?

**Mutable data** can be changed after it is created, while **immutable data** cannot. With immutable data, any modification produces a new value instead of changing the existing one.

Immutability simplifies reasoning because values do not change unexpectedly. That reduces hidden side effects, makes debugging easier, and improves predictability. It is especially useful in concurrent systems because immutable objects can be safely shared between threads without synchronization. Many concurrency bugs come from shared mutable state, so immutability removes an entire class of problems.

The trade-off is that immutability can create more objects, but in many systems the gains in safety and maintainability outweigh that cost.

## 4) Memory model: What’s the difference between the stack and the heap? How do scope and lifetime relate to each?

The **stack** is typically used for function call frames, local variables, and execution context. It is fast and automatically managed, and values stored there usually live only for the duration of the function call.

The **heap** is used for dynamically allocated data whose lifetime is more flexible. Objects on the heap can outlive the function that created them, as long as they are still referenced.

Scope and lifetime are related but not identical. **Scope** describes where a name is visible in code, while **lifetime** describes how long the underlying object exists in memory. A local variable may go out of scope, but the object it referenced can still remain alive on the heap if something else points to it.

## 5) OOP basics: Explain encapsulation, inheritance, and polymorphism. When is composition preferable to inheritance?

**Encapsulation** means keeping data and behavior together and protecting the internal state of an object so it cannot be modified in invalid ways from the outside.

**Inheritance** allows one class to extend another and reuse or specialize behavior. It is useful when there is a true *is-a* relationship, but it can also create tight coupling between base and derived classes.

**Polymorphism** means different concrete types can be used through the same interface or contract. This allows code to depend on behavior rather than specific implementations.

**Composition** is preferable when behavior should be built by combining smaller parts rather than inherited from a hierarchy. In modern design, composition is often favored because it reduces coupling, improves flexibility, and avoids fragile inheritance trees. If the relationship is not clearly *is-a*, composition is usually the better option.

## 6) APIs & contracts: What is an idempotent API operation? Give an example of an idempotent vs non-idempotent HTTP method.

An API operation is **idempotent** if making the same request multiple times with the same input leaves the system in the same final state as making it once.

For example, **PUT** is usually idempotent because it sets a resource to a specific state. Repeating the same PUT request does not keep changing the result. **POST** is usually non-idempotent because repeating it often creates multiple new resources.

Example:

- `PUT /users/42` with the same email value multiple times still leaves the user with the same final email.
- `POST /orders` multiple times may create multiple separate orders.

This matters in real systems because retries happen often due to network failures, timeouts, or uncertain client behavior. In practice, even POST operations can be made safer through idempotency keys.

## 7) Concurrency vs parallelism: Define both. What problems do race conditions and deadlocks cause, and how can you mitigate them?

**Concurrency** means dealing with multiple tasks in a coordinated or interleaved way. **Parallelism** means multiple tasks are actually executing at the same time, usually on different CPU cores.

A **race condition** happens when the result depends on timing or ordering between threads or processes accessing shared state. This causes inconsistent or unpredictable behavior.

A **deadlock** happens when two or more threads wait on each other indefinitely, so the system stops making progress.

To mitigate these issues, I would reduce shared mutable state, use immutability where possible, apply clear locking discipline, enforce consistent lock ordering, use timeouts where appropriate, and prefer message passing or queues for coordination. The deeper goal is not just adding synchronization, but reducing unsafe interaction between concurrent components.

## 8) Databases: When would you pick SQL vs NoSQL? What are indexes and how can they both help and hurt performance?

I would choose **SQL** when data relationships, consistency, and transactions are important. It is usually the right default for systems such as payments, orders, inventory, permissions, or accounting, where correctness matters and joins are common.

I would choose **NoSQL** when schema flexibility is important, access patterns are known in advance, or the workload is better modeled as key-value, document, event, or time-series data. It can also be useful when horizontal scaling is a central concern.

**Indexes** are additional data structures that help the database locate data faster. They can greatly improve read performance for filtering, sorting, and joins. However, they also have costs: they consume storage, slow down inserts and updates, and can increase database maintenance overhead.

So indexes help when query patterns justify them, but poorly chosen indexes can hurt performance instead of improving it.

## 9) Testing: Contrast unit, integration, and end-to-end tests. When should you mock, and what are the risks of over-mocking?

**Unit tests** verify small pieces of logic in isolation, such as functions or classes. They are fast and useful for validating business rules.

**Integration tests** verify that components work correctly together, such as an API with a database, queue, or cache. They provide stronger confidence than isolated unit tests because they test real interactions.

**End-to-end tests** validate the full system from the outside, often simulating real user behavior. They give the highest level of confidence but are slower, more brittle, and more expensive to maintain.

Mocking is useful when a dependency is external, slow, expensive, or non-deterministic, such as payment services, email providers, or third-party APIs. The risk of over-mocking is that tests start validating implementation details instead of real behavior. That can lead to tests passing even when the actual system fails, and it makes refactoring harder because tests become tightly coupled to internals.

A strong testing strategy uses all three levels in balance and mocks only where it makes sense.

## 10) Version control: Explain the differences between merge and rebase in Git. When would you favor one over the other?

**Merge** combines two branches while preserving their existing histories. It keeps a record that the branches diverged and later came together. It does not rewrite commit history.

**Rebase** takes commits from one branch and reapplies them on top of another base branch. This creates a cleaner and more linear history, but it rewrites commits.

I would favor **merge** when working on shared branches or when preserving the real integration history matters. I would favor **rebase** when cleaning up a local feature branch before merging, or when I want a more linear commit history.

A common team practice is to rebase local work to keep it clean, then merge or squash-merge into the main branch depending on repository policy. The choice should depend on collaboration workflow and whether rewriting history is safe.
