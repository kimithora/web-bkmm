# SOURCE CODE ACCESS AND CHANGE MANAGEMENT POLICY
## LAREH — WEB-BKMM PROJECT

**Software Name:** LAREH  
**Full Name:** Sistem Informasi Layanan, Manajemen Kebudayaan, dan Kolaborasi Mitra Kampus BKMM Jawa Barat  
**Software Organization:** Rantak Alam Wedding Organizer  
**Affiliated Organization:** Badan Kesatuan Mahasiswa Minang (BKMM) Jawa Barat  
**Development Year:** 2026  
**Document Type:** Source Code Governance Policy  
**Status:** Project Policy — Subject to Written Agreements  
**Classification:** Internal Technical Policy

---

## 1. PURPOSE

This document establishes the policies and procedures governing access, modification, maintenance, security, and management of the LAREH source code.

The objectives of this policy are to:

1. Protect the confidentiality and integrity of the LAREH source code.
2. Define authorized individuals and their access privileges.
3. Establish standardized source code modification procedures.
4. Maintain code quality, consistency, and traceability.
5. Prevent unauthorized access, modification, and distribution.
6. Establish secure development and deployment practices.
7. Define responsibilities for source code maintenance and system continuity.

This policy applies to all individuals involved in the development, maintenance, administration, and authorized operation of LAREH.

## 2. SCOPE

This policy covers all technical resources associated with the LAREH project, including:

- Backend source code.
- Frontend source code.
- Database models and migration files.
- API implementations and integrations.
- Authentication and authorization mechanisms.
- Application configurations.
- System documentation.
- Deployment scripts and configuration files.
- Development and testing resources.
- Repository history and version control records.

This policy applies to the project's authorized repositories, development environments, testing environments, and production deployment environments.

## 3. SOURCE CODE OWNERSHIP AND CLASSIFICATION

LAREH is proprietary software.

The source code and original development materials are subject to the applicable copyright arrangements established among the project contributors and relevant rights holders.

For access management purposes, project materials are classified as follows:

| Classification | Description | Access Principle |
|---|---|---|
| Public | Information explicitly approved for public distribution, such as selected project documentation. | Public access permitted. |
| Internal | Technical documentation and non-sensitive project information. | Authorized project members. |
| Confidential | Proprietary source code, internal architecture, and restricted development materials. | Specifically authorized individuals. |
| Restricted | Credentials, API secrets, private keys, personal data, and sensitive organizational information. | Strictly limited to authorized individuals with a legitimate need. |

The classification determines how information may be accessed, stored, shared, and distributed.

## 4. AUTHORIZED ACCESS

Access to the LAREH source code is limited to individuals who have been authorized by the relevant project or organizational representatives.

### 4.1 LAREH Development Team

The development team is responsible for the technical development and maintenance of the system.

Its responsibilities include:

- Backend and frontend development.
- Database structure and migration management.
- API development and integration.
- Bug fixing and technical maintenance.
- Code review and quality assurance.
- Deployment and technical documentation.
- Technical security improvements.

### 4.2 Authorized BKMM Personnel

BKMM may appoint specific personnel to receive source code access according to organizational requirements and the applicable written agreement.

Authorized personnel may:

- Review permitted source code components.
- Report technical issues.
- Request system modifications.
- Participate in approved maintenance activities.
- Perform authorized modifications under the agreed technical procedures.

Access does not automatically grant unrestricted authority to modify, redistribute, transfer, or commercially exploit the software.

### 4.3 Access Approval

Every source code access request must be approved by the appropriate authorized representatives.

Access approval should consider:

1. The identity of the requesting individual.
2. Their organizational or technical role.
3. The purpose of access.
4. The required access level.
5. The duration of access, where applicable.

Access must be reviewed when an individual's role or responsibilities change.

## 5. ACCESS CONTROL AND PERMISSION MANAGEMENT

Repository access shall follow the principle of least privilege.

Each individual should receive only the permissions necessary to perform their assigned responsibilities.

Recommended access levels:

| Access Level | Permissions |
|---|---|
| Read | View and clone authorized repository contents. |
| Write | Create branches and submit code changes. |
| Maintain | Manage repository workflows, branches, and selected repository settings. |
| Admin | Manage repository access, security settings, and administrative configuration. |

Administrative privileges should be restricted to designated individuals.

Where supported, the repository should use:

- Individual user accounts.
- Multi-factor authentication.
- Protected branches.
- Required pull request reviews.
- Restricted administrative permissions.
- Access logs and audit records.

Shared accounts and shared authentication credentials should not be used.

## 6. VERSION CONTROL MANAGEMENT

LAREH development shall use a version control system to maintain source code history and facilitate collaboration.

Git and GitHub may be used as the project's version control and repository management platforms.

### 6.1 Branch Management

The LAREH project uses a simplified Git branching structure consisting of three primary branches:

| Branch | Purpose |
|---|---|
| `develop` | Main development branch used for integrating ongoing development activities and approved code changes. |
| `test` | Testing and validation branch used to evaluate new features, system modifications, and bug fixes before integration into the development workflow. |
| `fix` | Bug correction branch used to implement and manage fixes for identified system issues. |

**Branch Usage Guidelines:**

1. `develop` serves as the primary branch for ongoing development and code integration.
2. `test` is used to validate functionality, identify defects, and perform regression testing.
3. `fix` is used to implement corrections for existing bugs and technical issues.
4. Changes must be tested before being integrated into `develop`.
5. Direct modifications to shared branches should be minimized. Pull requests and code reviews should be used where appropriate.
6. Branch changes and merges must be documented through meaningful commit messages.

All contributors must follow this branching structure to maintain consistency, traceability, and collaboration throughout the LAREH development process.

### 6.2 Commit Standards

Commit messages should be clear, concise, and descriptive.

Recommended prefixes include:

| Prefix | Purpose | Example |
|---|---|---|
| `feat` | New functionality | `feat: add booking management` |
| `fix` | Bug correction | `fix: resolve payment validation` |
| `docs` | Documentation updates | `docs: update source code policy` |
| `refactor` | Code restructuring | `refactor: improve booking service logic` |
| `style` | Formatting and styling | `style: update dashboard layout` |
| `test` | Testing changes | `test: add booking validation tests` |
| `chore` | Maintenance tasks | `chore: update dependencies` |

Commit messages should describe the actual changes and must not contain passwords, access tokens, or other confidential information.

### 6.3 Pull Request Requirements

Changes intended for integration into protected branches should be submitted through pull requests.

A pull request should include:

1. A clear description of the changes.
2. The purpose of the modification.
3. Related issue or task references, where applicable.
4. Testing results.
5. Potential impacts on existing functionality.
6. Additional notes for database migrations or configuration changes.

Changes should be reviewed by an authorized developer before being merged.

## 7. SOURCE CODE MODIFICATION PROCEDURE

All substantial source code modifications must follow a controlled development process.

The recommended procedure is:

1. Identify the requested modification.
2. Define the technical requirements and expected results.
3. Obtain the necessary authorization.
4. Create an appropriate development branch.
5. Implement the modification.
6. Perform unit, integration, or functional testing as appropriate.
7. Submit the changes for code review.
8. Resolve identified issues.
9. Merge approved changes into the appropriate branch.
10. Document the modification when necessary.

Modifications that affect critical functions, including authentication, authorization, payment processing, customer records, and database integrity, require particular care and appropriate testing.

## 8. CODE QUALITY AND TECHNICAL STANDARDS

All contributors should follow consistent programming and documentation practices.

The project should maintain the following standards:

- Readable and maintainable source code.
- Consistent naming conventions.
- Modular application structure.
- Appropriate separation of concerns.
- Input validation and error handling.
- Secure authentication and authorization.
- Proper database relationship management.
- Documented API behavior.
- Appropriate testing for critical functionality.

Sensitive business logic and security-related implementations should not be modified without understanding their dependencies and potential impact.

## 9. SECURITY AND CONFIDENTIALITY

All authorized individuals must protect source code and related technical information against unauthorized access, disclosure, alteration, or loss.

The following practices are mandatory:

1. Never commit passwords, secret keys, API tokens, or database credentials to the repository.
2. Store sensitive configuration values in environment variables or approved secret management systems.
3. Exclude local environment files such as `.env` from version control.
4. Restrict access to production credentials.
5. Use secure communication channels when sharing confidential technical information.
6. Keep development dependencies reasonably up to date.
7. Avoid exposing personal data in test files, logs, screenshots, or debugging output.
8. Report suspected security incidents immediately to the authorized project representatives.

If a secret is accidentally committed, removing it from the latest commit is not sufficient. The affected credential must be revoked or rotated, and repository history must be assessed for exposure.

## 10. DATABASE AND MIGRATION MANAGEMENT

Database structure changes must be handled carefully to preserve data integrity.

The following requirements apply:

- Database schema changes must be documented.
- Migration files must be included in version control.
- Migrations should be tested before production deployment.
- Destructive migrations require appropriate review and backup procedures.
- Production data must not be used for unauthorized testing.
- Database backups must be stored securely.
- Data restoration procedures should be periodically reviewed.

Any migration that may result in data loss must receive explicit approval from the responsible technical and organizational representatives.

## 11. TESTING AND DEPLOYMENT

Before deployment, changes must undergo testing appropriate to their level of risk.

Testing may include:

- Unit testing.
- Integration testing.
- Functional testing.
- Authentication and authorization testing.
- Input validation testing.
- Database migration testing.
- Regression testing.
- User acceptance testing.

Production deployment must be performed by authorized personnel using approved procedures.

Where possible, deployment should include:

1. A verified release version.
2. A recent database backup.
3. Configuration validation.
4. Migration verification.
5. Post-deployment functional checks.
6. A rollback or recovery plan.

Direct unreviewed modifications to production source code should be avoided.

## 12. THIRD-PARTY DEPENDENCIES

Third-party libraries, frameworks, packages, and external resources must be managed responsibly.

Contributors must:

1. Verify the license of newly introduced dependencies.
2. Use reputable and maintained packages where possible.
3. Avoid unauthorized or unlicensed assets.
4. Document relevant dependencies and versions.
5. Review potential security vulnerabilities.
6. Comply with applicable third-party license obligations.

Third-party license information must be maintained in `THIRD_PARTY_LICENSES.md`.

## 13. UNAUTHORIZED ACTIVITIES

The following activities are prohibited unless expressly authorized by the relevant rights holders and permitted under applicable law:

1. Sharing source code with unauthorized individuals.
2. Publishing confidential repository contents.
3. Copying or distributing LAREH as an unauthorized software product.
4. Modifying production code without approval.
5. Bypassing repository access controls.
6. Using another person's account or credentials.
7. Removing copyright or proprietary notices.
8. Introducing malicious code or unauthorized backdoors.
9. Using organizational data for unrelated purposes.
10. Transferring source code or repository access to unauthorized third parties.

Violations may result in access revocation and other measures in accordance with applicable agreements and laws.

## 14. ACCESS REVOCATION AND PROJECT TRANSITION

Repository access may be revoked when:

- An individual no longer participates in the project.
- An authorization period expires.
- An individual's organizational responsibilities change.
- A security risk or policy violation is identified.
- The applicable cooperation agreement is terminated.

Upon access revocation, the responsible representatives should ensure that:

1. Repository permissions are updated.
2. Shared credentials are replaced where necessary.
3. Confidential local copies are handled according to applicable agreements.
4. Outstanding technical tasks are documented.
5. Relevant project materials are transferred to authorized personnel.
6. System continuity and operational access are maintained where contractually required.

Revocation of access does not automatically transfer or extinguish any copyright ownership or other intellectual property rights.

## 15. POLICY COMPLIANCE

All contributors and authorized users are expected to comply with this policy.

Exceptions must receive prior written approval from the appropriate authorized representatives and must not conflict with applicable laws, intellectual property rights, or third-party license obligations.

This policy may be reviewed and updated when significant changes occur in:

- Project architecture.
- Development workflows.
- Repository management.
- Security requirements.
- Organizational responsibilities.
- Applicable legal obligations.

## 16. LEGAL FRAMEWORK

This policy is intended to operate in accordance with applicable laws and regulations of the Republic of Indonesia, including:

1. Law Number 28 of 2014 concerning Copyright.
2. Law Number 27 of 2022 concerning Personal Data Protection.
3. Other applicable intellectual property, information technology, and data security regulations.

This policy does not replace the applicable licensing agreements, intellectual property agreements, or data protection agreements.

## 17. RELATED DOCUMENTS

This document should be read together with:

| Document | Purpose |
|---|---|
| `LICENSE` | Software licensing conditions and usage restrictions. |
| `COPYRIGHT.md` | Copyright attribution and ownership statement. |
| `INTELLECTUAL_PROPERTY.md` | Intellectual property principles and ownership framework. |
| `THIRD_PARTY_LICENSES.md` | Third-party component and license register. |
| Developer Contribution and Intellectual Property Agreement | Internal developer contribution and ownership arrangements. |
| LAREH Software Licensing and Commercial Cooperation Agreement | Organizational licensing and cooperation arrangements. |
| Data Protection and Confidentiality Agreement | Data processing, confidentiality, and security obligations. |

---

**© 2026 LAREH Development Team. All Rights Reserved.**

This policy establishes the source code governance framework for LAREH. All access, modification, maintenance, and distribution activities must comply with this document, the applicable written agreements, and the laws and regulations of the Republic of Indonesia.