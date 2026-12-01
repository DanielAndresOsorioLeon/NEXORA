CREATE EXTENSION IF NOT EXISTS pgcrypto;

CREATE SCHEMA IF NOT EXISTS identity;
CREATE SCHEMA IF NOT EXISTS tenant;
CREATE SCHEMA IF NOT EXISTS residential;
CREATE SCHEMA IF NOT EXISTS parking;
CREATE SCHEMA IF NOT EXISTS access;

COMMENT ON SCHEMA identity IS 'NEXORA Identity Service';
COMMENT ON SCHEMA tenant IS 'NEXORA Tenant Service';
COMMENT ON SCHEMA residential IS 'NEXORA Residential Service';
COMMENT ON SCHEMA parking IS 'NEXORA Parking Service';
COMMENT ON SCHEMA access IS 'NEXORA Access Service';

SELECT
    schema_name
FROM information_schema.schemata
WHERE schema_name IN (
    'identity',
    'tenant',
    'residential',
    'parking',
    'access'
)
ORDER BY schema_name;
