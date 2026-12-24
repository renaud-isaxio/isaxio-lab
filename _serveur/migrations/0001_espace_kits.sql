-- Espace privé des kits (brief du 24/12/2026). Base D1 « lab-isaxio-kits ».
CREATE TABLE achats (stripe TEXT NOT NULL, kit TEXT NOT NULL, email TEXT NOT NULL, produit TEXT NOT NULL, renonciation TEXT, le INTEGER NOT NULL, PRIMARY KEY (stripe, kit));
CREATE INDEX achats_email ON achats (email);
CREATE TABLE liens (hash TEXT PRIMARY KEY, email TEXT NOT NULL, expire INTEGER NOT NULL, usages INTEGER NOT NULL DEFAULT 0);
CREATE TABLE sessions (hash TEXT PRIMARY KEY, email TEXT NOT NULL, expire INTEGER NOT NULL);
CREATE TABLE ouvertures (email TEXT NOT NULL, kit TEXT NOT NULL, ip TEXT NOT NULL, le INTEGER NOT NULL);
CREATE INDEX ouvertures_email ON ouvertures (email, le);
CREATE TABLE demandes (qui TEXT NOT NULL, le INTEGER NOT NULL);
CREATE INDEX demandes_qui ON demandes (qui, le);
CREATE TABLE signalements (email TEXT NOT NULL, semaine TEXT NOT NULL, PRIMARY KEY (email, semaine));
