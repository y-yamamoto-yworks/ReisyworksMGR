1. About Reisyworks
Reisyworks is a suite of systems for registering and managing property information in the real estate sales industry. It is primarily intended for real estate sales agencies and agents (both corporations and individuals) to manage their property data.

Reisyworks consists of multiple projects, including ReisyworksDB (database setup project), ReisyworksMGR (sales property data management project), and ReisyworksAPI (sales property information API project).

A Docker test environment is also available to try it out:

[https://github.com/y-yamamoto-yworks/Reisyworks-Docker](https://github.com/y-yamamoto-yworks/Reisyworks-Docker)

2. About ReisyworksMGR (Property Sales Data Management Project)
ReisyworksMGR is a project for managing property information data in Reisyworks. It uses the database built with ReisyworksDB.
3. About the ReisyworksMGR License
The source code of this software is copyrighted by Yasuhiro Yamamoto and may be used under the terms of the AGPLv3 with an additional exception clause.

* **Operation and direct modification by end users (no disclosure required):**
End users such as property management companies and self-managing owners (whether individuals, corporations, or organizations) who directly operate or modify this program themselves—without outsourcing to an external party—for their own business or activities, operating their own website, or providing information or services to their own customers or users are exempt from the source code disclosure requirement under Section 13 of the AGPLv3. Feel free to use it with peace of mind.
* **Outsourced modification and operation by contractors, system integrators, etc. (disclosure required):**
If a third party—such as a software development company, contractor, system integrator, or freelancer—modifies, builds, or operates this program on behalf of an end user (including contract development, outsourcing, setup/deployment services, feature additions, or maintenance), the exception does not apply, and the source code disclosure requirement under the AGPLv3 remains in effect.
* **Managed / SaaS offerings of this program (disclosure required):**
If this program itself (or a substantially equivalent hosting, SaaS, PaaS, or managed service) is provided or resold as a service to third parties, the exception does not apply, and the source code disclosure requirement under the AGPLv3 remains in effect.

*Note: In cases where the disclosure requirement applies, you must obtain a separate commercial license from the copyright holder to be exempt from disclosing the source code.*

For details and the official terms, please refer to the `LICENSE` file.

4. Operating Environment
The development environment is as follows:

* OS: Ubuntu 24.04
* Nginx 1.24.0
* PostgreSQL 16
* Python 3.12
* Django 5.2
