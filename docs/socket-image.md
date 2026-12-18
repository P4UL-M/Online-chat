# Socket image

Packages only the PHP/Ratchet service `php bin/chat-server.php`, port 8090. The Apache/PHP frontend is not included. Application files remain identical to production source b21b5e87751add22296447cea2016627ae188b9e; packaging introduces no application behavior change.

The hosted GitHub worker builds linux/amd64 with pinned PHP 8.5.4 and Composer images, installs the existing lockfile, lints both PHP files and checks a real WebSocket handshake. No chat message is sent: the test does not access MySQL. Publication uses the already tested image, tagged by full source SHA, and records the registry digest. No latest tag is moved. Run the workflow manually with publish=true after reviewing its source revision. The publish job verifies the source repository and actual package visibility before and after publication. Public source may publish a public or private image; private source requires a private package and anonymous registry denial. It pulls the digest back and checks its image ID, architecture and revision against the tested image. The digest artifact includes JSON provenance.

Runtime inputs, excluded from the build context:

- Mount the existing dotenv file read-only at `/app/src/.env` with permissions readable by UID/GID 33. Expected names: USER_MYSQL and PWSD_MYSQL. They are never Docker build arguments.
- The unmodified source uses MySQL `host=localhost`, database `historique`. PDO therefore requires the local MySQL Unix socket mounted at the socket path reported by `php -i` in the image. Host networking alone does not supply that socket. Preserve database grants and client identity and test on an isolated copy before activation.
- Preserve the existing proxy routing to port 8090. Port mapping and native-service shutdown are a separate operation; no production deployment is performed by this workflow.

The source reads PWSD_MYSQL through both $_SERVER and $_ENV. Preserve the existing dotenv/runtime environment behavior; the CI supplies a dummy value. A successful image build and handshake do not validate historical message storage, credentials, proxy behavior or a migration of the native service.

The package name `watson-poool-chat-socket` is distinct from the existing public package `poool-chat-socket`. Both names currently publish only source that is already public on GitHub, with no dotenv or production data. Actual visibility is recorded rather than described as private. No existing public package is deleted or reclassified.
