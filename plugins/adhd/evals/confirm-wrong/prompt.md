---
max_turns: 3
---

/adhd:adhd So the middleware checks the token on every single request, and it also handles the admin role check, right?

`src/middleware.js`
```js
1  const PUBLIC = ["/login", "/health"];
2  export function auth(req, res, next) {
3    if (PUBLIC.includes(req.path)) return next();
4    const user = verifyToken(req.headers.authorization);
5    if (!user) return res.status(401).end();
6    req.user = user;
7    next();
8  }
```

`src/routes/admin.js`
```js
1  router.delete("/users/:id", (req, res) => {
2    if (req.user.role !== "admin") return res.status(403).end();
3    deleteUser(req.params.id);
4    res.status(204).end();
5  });
```

The `auth` middleware is registered globally, before all routes.

