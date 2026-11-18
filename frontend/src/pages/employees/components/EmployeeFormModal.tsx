import React, { useEffect } from 'react';
import { useForm } from 'react-hook-form';
import { zodResolver } from '@hookform/resolvers/zod';
import * as z from 'zod';
import { Modal } from '../../../components/common/Modal';
import { Button } from '../../../components/common/Button';
import { Input } from '../../../components/common/Input';
import { Select } from '../../../components/common/Select';
import { Employee, CreateEmployeePayload } from '../../../types/employee.types';

const employeeSchema = z.object({
  employee_id: z
    .string()
    .min(3, 'Employee ID must be at least 3 characters')
    .max(20, 'Employee ID cannot exceed 20 characters')
    .regex(/^[A-Za-z0-9_-]+$/, 'Alphanumeric, hyphens, and underscores only'),
  employee_name: z.string().min(2, 'Name is required'),
  email: z.string().email('Invalid email address format'),
  department: z.string().min(2, 'Department is required'),
  designation: z.string().min(2, 'Designation is required'),
  joining_date: z.string().regex(/^\d{4}-\d{2}-\d{2}$/, 'Format must be YYYY-MM-DD'),
  employment_status: z.enum(['ACTIVE', 'INACTIVE', 'PROBATION', 'TERMINATED', 'ON_LEAVE']),
  location: z.string().optional(),
  manager: z.string().optional(),
});

type EmployeeFormValues = z.infer<typeof employeeSchema>;

export interface EmployeeFormModalProps {
  isOpen: boolean;
  onClose: () => void;
  onSubmit: (data: CreateEmployeePayload) => Promise<void>;
  initialData?: Employee | null;
  isLoading?: boolean;
}

export const EmployeeFormModal: React.FC<EmployeeFormModalProps> = ({
  isOpen,
  onClose,
  onSubmit,
  initialData,
  isLoading = false,
}) => {
  const isEditing = Boolean(initialData);

  const {
    register,
    handleSubmit,
    reset,
    formState: { errors },
  } = useForm<EmployeeFormValues>({
    resolver: zodResolver(employeeSchema),
    defaultValues: {
      employee_id: '',
      employee_name: '',
      email: '',
      department: 'Engineering',
      designation: '',
      joining_date: new Date().toISOString().slice(0, 10),
      employment_status: 'ACTIVE',
      location: '',
      manager: '',
    },
  });

  useEffect(() => {
    if (initialData) {
      reset({
        employee_id: initialData.employee_id,
        employee_name: initialData.employee_name,
        email: initialData.email,
        department: initialData.department,
        designation: initialData.designation,
        joining_date: initialData.joining_date,
        employment_status: initialData.employment_status,
        location: initialData.location || '',
        manager: initialData.manager || '',
      });
    } else {
      reset({
        employee_id: '',
        employee_name: '',
        email: '',
        department: 'Engineering',
        designation: '',
        joining_date: new Date().toISOString().slice(0, 10),
        employment_status: 'ACTIVE',
        location: '',
        manager: '',
      });
    }
  }, [initialData, reset, isOpen]);

  const onFormSubmit = async (values: EmployeeFormValues) => {
    await onSubmit(values as CreateEmployeePayload);
    onClose();
  };

  return (
    <Modal
      isOpen={isOpen}
      onClose={onClose}
      title={isEditing ? `Edit Employee (${initialData?.employee_id})` : 'Register New Employee'}
      description="Enter the personnel information below to establish or update workforce records."
      maxWidth="xl"
    >
      <form onSubmit={handleSubmit(onFormSubmit)} className="space-y-4 pt-2">
        <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
          <Input
            label="Employee ID"
            placeholder="e.g. EMP10245"
            disabled={isEditing}
            {...register('employee_id')}
            error={errors.employee_id?.message}
            required
          />

          <Input
            label="Full Legal Name"
            placeholder="e.g. Aditi Roy"
            {...register('employee_name')}
            error={errors.employee_name?.message}
            required
          />
        </div>

        <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
          <Input
            label="Corporate Email"
            type="email"
            placeholder="e.g. a.roy@enterprise.com"
            {...register('email')}
            error={errors.email?.message}
            required
          />

          <Input
            label="Department"
            placeholder="e.g. Engineering, Finance, Operations"
            {...register('department')}
            error={errors.department?.message}
            required
          />
        </div>

        <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
          <Input
            label="Designation / Role"
            placeholder="e.g. Senior Software Engineer"
            {...register('designation')}
            error={errors.designation?.message}
            required
          />

          <Input
            label="Joining Date"
            type="date"
            {...register('joining_date')}
            error={errors.joining_date?.message}
            required
          />
        </div>

        <div className="grid grid-cols-1 sm:grid-cols-3 gap-4">
          <Select
            label="Employment Status"
            options={[
              { label: 'Active', value: 'ACTIVE' },
              { label: 'Probation', value: 'PROBATION' },
              { label: 'On Leave', value: 'ON_LEAVE' },
              { label: 'Inactive', value: 'INACTIVE' },
              { label: 'Terminated', value: 'TERMINATED' },
            ]}
            {...register('employment_status')}
            error={errors.employment_status?.message}
          />

          <Input
            label="Location / Branch"
            placeholder="e.g. Bangalore, Mumbai"
            {...register('location')}
          />

          <Input
            label="Reporting Manager"
            placeholder="e.g. Anita Sharma"
            {...register('manager')}
          />
        </div>

        <div className="flex items-center justify-end gap-3 pt-4 border-t border-neutral-100">
          <Button variant="secondary" size="md" type="button" onClick={onClose} disabled={isLoading}>
            Cancel
          </Button>
          <Button variant="primary" size="md" type="submit" isLoading={isLoading}>
            {isEditing ? 'Save Changes' : 'Create Record'}
          </Button>
        </div>
      </form>
    </Modal>
  );
};
